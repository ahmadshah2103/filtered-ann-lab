"""Columnar / bitmap predicate evaluators for production VectorDB filter shapes."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.workloads.predicates import bitmap_to_ids, roaring_nbytes


def _as_bitmap(ids: np.ndarray) -> BitMap:
    if ids.size == 0:
        return BitMap()
    return BitMap(np.ascontiguousarray(ids, dtype=np.uint32))


def _mask_ids(mask: np.ndarray) -> np.ndarray:
    return np.flatnonzero(mask).astype(np.int32)


def _postings_from_column(values: np.ndarray) -> dict[int, BitMap]:
    buckets: dict[int, list[int]] = {}
    for i, v in enumerate(values.tolist()):
        buckets.setdefault(int(v), []).append(i)
    return {k: BitMap(members) for k, members in buckets.items()}


def _union_postings(postings: dict[int, BitMap], keys: tuple[int, ...] | list[int]) -> BitMap:
    acc = BitMap()
    for key in keys:
        post = postings.get(int(key))
        if post is not None:
            acc = acc.union(post)
    return acc


def _sorted_range_ids(order: np.ndarray, sorted_vals: np.ndarray, lo: float, hi: float) -> np.ndarray:
    left = int(np.searchsorted(sorted_vals, lo, side="left"))
    right = int(np.searchsorted(sorted_vals, hi, side="right"))
    if right <= left:
        return np.empty(0, dtype=np.int32)
    return np.ascontiguousarray(order[left:right], dtype=np.int32)


@dataclass
class EvalResult:
    bitmap: BitMap
    matching_ids: np.ndarray
    n_match: int
    selectivity: float


class _BaseEvaluator:
    n: int

    def _result(self, bitmap: BitMap) -> EvalResult:
        ids = bitmap_to_ids(bitmap)
        return EvalResult(
            bitmap=bitmap,
            matching_ids=ids,
            n_match=int(ids.size),
            selectivity=float(ids.size) / float(max(self.n, 1)),
        )

    def nbytes(self) -> int:
        raise NotImplementedError


@dataclass
class MultiTenantAclTable:
    tenant_id: np.ndarray
    acl_group: np.ndarray
    deleted: np.ndarray
    n_tenants: int
    n_acl_groups: int

    @property
    def n(self) -> int:
        return int(self.tenant_id.shape[0])


class MultiTenantAclEvaluator(_BaseEvaluator):
    """`tenant_id = T AND acl_group IN (...) AND deleted = false`."""

    def __init__(self, table: MultiTenantAclTable) -> None:
        self.table = table
        self.n = table.n
        self._tenant = _postings_from_column(table.tenant_id)
        self._acl = _postings_from_column(table.acl_group)
        live = np.flatnonzero(table.deleted == 0).astype(np.int32)
        self._live = _as_bitmap(live)
        self._deleted_col = table.deleted

    def evaluate(
        self,
        tenant_id: int,
        acl_groups: tuple[int, ...],
        deleted: bool = False,
    ) -> EvalResult:
        tenant = self._tenant.get(int(tenant_id), BitMap())
        acl = _union_postings(self._acl, acl_groups)
        live = self._live if not deleted else _as_bitmap(
            np.flatnonzero(self._deleted_col != 0).astype(np.int32)
        )
        return self._result(tenant.intersection(acl).intersection(live))

    def brute_force(
        self,
        tenant_id: int,
        acl_groups: tuple[int, ...],
        deleted: bool = False,
    ) -> np.ndarray:
        groups = np.asarray(acl_groups, dtype=np.int32)
        mask = (
            (self.table.tenant_id == int(tenant_id))
            & np.isin(self.table.acl_group, groups)
            & (self.table.deleted == (1 if deleted else 0))
        )
        return _mask_ids(mask)

    def nbytes(self) -> int:
        total = int(
            self.table.tenant_id.nbytes + self.table.acl_group.nbytes + self.table.deleted.nbytes
        )
        total += roaring_nbytes(self._live)
        for bm in list(self._tenant.values()) + list(self._acl.values()):
            total += roaring_nbytes(bm)
        return total


@dataclass
class EcommerceTable:
    category: np.ndarray
    price: np.ndarray
    in_stock: np.ndarray
    rating: np.ndarray
    n_categories: int

    @property
    def n(self) -> int:
        return int(self.category.shape[0])


class EcommerceCompoundEvaluator(_BaseEvaluator):
    """`category = X AND price BETWEEN [low, high] AND in_stock AND rating >= 4`."""

    def __init__(self, table: EcommerceTable) -> None:
        self.table = table
        self.n = table.n
        self._category = _postings_from_column(table.category)
        self._price_order = np.argsort(table.price, kind="mergesort")
        self._price_sorted = table.price[self._price_order]
        stock = np.flatnonzero(table.in_stock != 0).astype(np.int32)
        rated = np.flatnonzero(table.rating >= 4.0).astype(np.int32)
        self._stock = _as_bitmap(stock)
        self._rated = _as_bitmap(rated)

    def evaluate(
        self,
        category: int,
        price_lo: float,
        price_hi: float,
        in_stock: bool = True,
        min_rating: float = 4.0,
    ) -> EvalResult:
        cat = self._category.get(int(category), BitMap())
        price_ids = _sorted_range_ids(self._price_order, self._price_sorted, price_lo, price_hi)
        price = _as_bitmap(price_ids)
        stock = self._stock if in_stock else _as_bitmap(
            np.flatnonzero(self.table.in_stock == 0).astype(np.int32)
        )
        rated = (
            self._rated
            if abs(float(min_rating) - 4.0) < 1e-12
            else _as_bitmap(np.flatnonzero(self.table.rating >= float(min_rating)).astype(np.int32))
        )
        return self._result(cat.intersection(price).intersection(stock).intersection(rated))

    def brute_force(
        self,
        category: int,
        price_lo: float,
        price_hi: float,
        in_stock: bool = True,
        min_rating: float = 4.0,
    ) -> np.ndarray:
        mask = (
            (self.table.category == int(category))
            & (self.table.price >= float(price_lo))
            & (self.table.price <= float(price_hi))
            & (self.table.in_stock == (1 if in_stock else 0))
            & (self.table.rating >= float(min_rating))
        )
        return _mask_ids(mask)

    def nbytes(self) -> int:
        total = int(
            self.table.category.nbytes
            + self.table.price.nbytes
            + self.table.in_stock.nbytes
            + self.table.rating.nbytes
            + self._price_order.nbytes
        )
        total += roaring_nbytes(self._stock) + roaring_nbytes(self._rated)
        for bm in self._category.values():
            total += roaring_nbytes(bm)
        return total


@dataclass
class TimeWindowTable:
    timestamp_days: np.ndarray
    source: np.ndarray
    now_day: float
    n_sources: int
    horizon_days: float = 300.0

    @property
    def n(self) -> int:
        return int(self.timestamp_days.shape[0])


class TimeWindowDriftEvaluator(_BaseEvaluator):
    """`timestamp >= now - window AND source IN (...)`."""

    def __init__(self, table: TimeWindowTable) -> None:
        self.table = table
        self.n = table.n
        self._source = _postings_from_column(table.source)
        self._ts_order = np.argsort(table.timestamp_days, kind="mergesort")
        self._ts_sorted = table.timestamp_days[self._ts_order]

    def evaluate(self, window_days: float, sources: tuple[int, ...]) -> EvalResult:
        lo = float(self.table.now_day) - float(window_days)
        ts_ids = _sorted_range_ids(
            self._ts_order, self._ts_sorted, lo, float(self.table.now_day) + 1e-9
        )
        src = _union_postings(self._source, sources)
        return self._result(_as_bitmap(ts_ids).intersection(src))

    def brute_force(self, window_days: float, sources: tuple[int, ...]) -> np.ndarray:
        lo = float(self.table.now_day) - float(window_days)
        mask = (self.table.timestamp_days >= lo) & np.isin(
            self.table.source, np.asarray(sources, dtype=np.int32)
        )
        return _mask_ids(mask)

    def nbytes(self) -> int:
        total = int(
            self.table.timestamp_days.nbytes + self.table.source.nbytes + self._ts_order.nbytes
        )
        for bm in self._source.values():
            total += roaring_nbytes(bm)
        return total


@dataclass
class MultiLabelTable:
    tags: np.ndarray  # (n, n_tags) uint8
    deprecated: np.ndarray
    n_tags: int

    @property
    def n(self) -> int:
        return int(self.tags.shape[0])


class MultiLabelAndNotEvaluator(_BaseEvaluator):
    """`tag_a AND tag_b AND NOT deprecated`, plus broader OR unions."""

    def __init__(self, table: MultiLabelTable) -> None:
        self.table = table
        self.n = table.n
        self._tag_postings: list[BitMap] = []
        for t in range(table.n_tags):
            ids = np.flatnonzero(table.tags[:, t] != 0).astype(np.int32)
            self._tag_postings.append(_as_bitmap(ids))
        live = np.flatnonzero(table.deprecated == 0).astype(np.int32)
        self._live = _as_bitmap(live)

    def evaluate_and(
        self,
        tag_a: int,
        tag_b: int,
        exclude_deprecated: bool = True,
    ) -> EvalResult:
        acc = self._tag_postings[int(tag_a)].intersection(self._tag_postings[int(tag_b)])
        if exclude_deprecated:
            acc = acc.intersection(self._live)
        return self._result(acc)

    def evaluate_or(
        self,
        tags: tuple[int, ...],
        exclude_deprecated: bool = True,
    ) -> EvalResult:
        acc = BitMap()
        for t in tags:
            acc = acc.union(self._tag_postings[int(t)])
        if exclude_deprecated:
            acc = acc.intersection(self._live)
        return self._result(acc)

    def brute_force_and(
        self,
        tag_a: int,
        tag_b: int,
        exclude_deprecated: bool = True,
    ) -> np.ndarray:
        mask = (self.table.tags[:, int(tag_a)] != 0) & (self.table.tags[:, int(tag_b)] != 0)
        if exclude_deprecated:
            mask = mask & (self.table.deprecated == 0)
        return _mask_ids(mask)

    def brute_force_or(
        self,
        tags: tuple[int, ...],
        exclude_deprecated: bool = True,
    ) -> np.ndarray:
        mask = np.zeros(self.n, dtype=bool)
        for t in tags:
            mask |= self.table.tags[:, int(t)] != 0
        if exclude_deprecated:
            mask = mask & (self.table.deprecated == 0)
        return _mask_ids(mask)

    def nbytes(self) -> int:
        total = int(self.table.tags.nbytes + self.table.deprecated.nbytes)
        total += roaring_nbytes(self._live)
        for bm in self._tag_postings:
            total += roaring_nbytes(bm)
        return total


@dataclass
class GeoComplianceTable:
    region: np.ndarray
    pii_cleared: np.ndarray
    doc_type: np.ndarray
    n_regions: int
    n_doc_types: int
    compliance_bits: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=np.uint8))

    @property
    def n(self) -> int:
        return int(self.region.shape[0])


class GeoComplianceEvaluator(_BaseEvaluator):
    """`region IN (...) AND pii_cleared = true AND doc_type = X`."""

    def __init__(self, table: GeoComplianceTable) -> None:
        self.table = table
        self.n = table.n
        self._region = _postings_from_column(table.region)
        self._doc_type = _postings_from_column(table.doc_type)
        cleared = np.flatnonzero(table.pii_cleared != 0).astype(np.int32)
        self._cleared = _as_bitmap(cleared)

    def evaluate(
        self,
        regions: tuple[int, ...],
        doc_type: int,
        pii_cleared: bool = True,
    ) -> EvalResult:
        region = _union_postings(self._region, regions)
        dtype = self._doc_type.get(int(doc_type), BitMap())
        cleared = (
            self._cleared
            if pii_cleared
            else _as_bitmap(np.flatnonzero(self.table.pii_cleared == 0).astype(np.int32))
        )
        return self._result(region.intersection(cleared).intersection(dtype))

    def brute_force(
        self,
        regions: tuple[int, ...],
        doc_type: int,
        pii_cleared: bool = True,
    ) -> np.ndarray:
        mask = (
            np.isin(self.table.region, np.asarray(regions, dtype=np.int32))
            & (self.table.pii_cleared == (1 if pii_cleared else 0))
            & (self.table.doc_type == int(doc_type))
        )
        return _mask_ids(mask)

    def nbytes(self) -> int:
        total = int(
            self.table.region.nbytes
            + self.table.pii_cleared.nbytes
            + self.table.doc_type.nbytes
            + self.table.compliance_bits.nbytes
        )
        total += roaring_nbytes(self._cleared)
        for bm in list(self._region.values()) + list(self._doc_type.values()):
            total += roaring_nbytes(bm)
        return total
