"""General predicate AST, attribute tables, and Roaring predicate index."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from pyroaring import BitMap

PREDICATE_TYPES: tuple[str, ...] = ("equality", "range", "compound")


@dataclass(frozen=True)
class Eq:
    attr: str
    values: tuple[int, ...]


@dataclass(frozen=True)
class Range:
    attr: str
    lo: float
    hi: float


@dataclass(frozen=True)
class And:
    left: Predicate
    right: Predicate


@dataclass(frozen=True)
class Or:
    left: Predicate
    right: Predicate


Predicate = Eq | Range | And | Or


@dataclass
class AttributeTable:
    """Per-vector structured attributes used by equality / range / compound filters."""

    category: np.ndarray  # high-cardinality categorical, int32
    price: np.ndarray  # float64
    timestamp: np.ndarray  # float64
    n_categories: int

    @property
    def n(self) -> int:
        return int(self.category.shape[0])


def roaring_nbytes(bitmap: BitMap) -> int:
    stats = bitmap.get_statistics()
    return int(
        stats["n_bytes_array_containers"]
        + stats["n_bytes_run_containers"]
        + stats["n_bytes_bitset_containers"]
        + 32
    )


def bitmap_to_ids(bitmap: BitMap) -> np.ndarray:
    if len(bitmap) == 0:
        return np.empty(0, dtype=np.int32)
    raw = np.frombuffer(bitmap.to_array(), dtype=np.uint32)
    return raw.astype(np.int32, copy=False)


def mask_from_bitmap(n: int, bitmap: BitMap) -> np.ndarray:
    mask = np.zeros(n, dtype=np.uint8)
    ids = bitmap_to_ids(bitmap)
    if ids.size:
        mask[ids] = 1
    return mask


class PredicateIndex:
    """Evaluate arbitrary equality / range / compound predicates into a Roaring bitmap.

    Categorical attributes use inverted Roaring postings. Numeric attributes keep a
    sorted value index so range predicates become two binary searches plus a bitmap
    of the matching offsets. Compound predicates compose with Roaring AND/OR.
    """

    def __init__(self, attrs: AttributeTable) -> None:
        self.attrs = attrs
        n = attrs.n
        self._cat_postings: dict[int, BitMap] = {}
        buckets: dict[int, list[int]] = {}
        for i, c in enumerate(attrs.category.tolist()):
            buckets.setdefault(int(c), []).append(i)
        for c, members in buckets.items():
            self._cat_postings[c] = BitMap(members)

        self._price_order = np.argsort(attrs.price, kind="mergesort")
        self._price_sorted = attrs.price[self._price_order]
        self._ts_order = np.argsort(attrs.timestamp, kind="mergesort")
        self._ts_sorted = attrs.timestamp[self._ts_order]
        self._n = n

    def nbytes(self) -> int:
        total = int(
            self.attrs.category.nbytes
            + self.attrs.price.nbytes
            + self.attrs.timestamp.nbytes
            + self._price_order.nbytes
            + self._ts_order.nbytes
        )
        for bm in self._cat_postings.values():
            total += roaring_nbytes(bm)
        return total

    def evaluate(self, pred: Predicate) -> BitMap:
        if isinstance(pred, Eq):
            acc = BitMap()
            if pred.attr != "category":
                raise ValueError(f"equality is defined on categorical attrs, got {pred.attr}")
            for v in pred.values:
                post = self._cat_postings.get(int(v))
                if post is not None:
                    acc = acc.union(post)
            return acc
        if isinstance(pred, Range):
            return self._eval_range(pred)
        if isinstance(pred, And):
            return self.evaluate(pred.left).intersection(self.evaluate(pred.right))
        if isinstance(pred, Or):
            return self.evaluate(pred.left).union(self.evaluate(pred.right))
        raise TypeError(f"unknown predicate {type(pred)!r}")

    def _eval_range(self, pred: Range) -> BitMap:
        if pred.attr == "price":
            order, sorted_vals = self._price_order, self._price_sorted
        elif pred.attr == "timestamp":
            order, sorted_vals = self._ts_order, self._ts_sorted
        else:
            raise ValueError(f"range is defined on numeric attrs, got {pred.attr}")
        lo = int(np.searchsorted(sorted_vals, pred.lo, side="left"))
        hi = int(np.searchsorted(sorted_vals, pred.hi, side="right"))
        if hi <= lo:
            return BitMap()
        return BitMap(np.ascontiguousarray(order[lo:hi], dtype=np.uint32))

    def matching_ids(self, pred: Predicate) -> np.ndarray:
        return bitmap_to_ids(self.evaluate(pred))
