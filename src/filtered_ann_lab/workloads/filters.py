"""Selectivity sweep, correlation regimes, and general predicate workloads."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from filtered_ann_lab.workloads.predicates import (
    PREDICATE_TYPES,
    And,
    AttributeTable,
    Eq,
    Or,
    Predicate,
    PredicateIndex,
    Range,
    bitmap_to_ids,
    mask_from_bitmap,
)
from filtered_ann_lab.workloads.vectors import ClusteredDataset

SELECTIVITIES: tuple[float, ...] = (0.0005, 0.001, 0.005, 0.01, 0.05, 0.10, 0.25, 0.50)
CORRELATION_REGIMES: tuple[str, ...] = ("uncorrelated", "positive", "adversarial")
EXTREME_TRAP_REGIME = "extreme_trap"
V5_ABLATION_REGIMES: tuple[str, ...] = ("extreme_trap", "uncorrelated", "adversarial")


@dataclass
class FilterQuery:
    query: np.ndarray
    predicate: Predicate
    matching_ids: np.ndarray
    matching_mask: np.ndarray
    selectivity: float
    regime: str
    predicate_type: str
    query_cluster: int


@dataclass
class FilterWorkload:
    dataset: ClusteredDataset
    attrs: AttributeTable
    index: PredicateIndex
    regime: str
    selectivity: float
    predicate_type: str
    queries: list[FilterQuery]
    query_indexes: list[PredicateIndex] | None = None


def _target_count(n: int, selectivity: float) -> int:
    return max(1, min(n, int(round(n * selectivity))))


def _cluster_order_by_distance(centers: np.ndarray, query_cluster: int) -> np.ndarray:
    c = centers[query_cluster]
    d2 = np.sum((centers - c) ** 2, axis=1)
    return np.argsort(d2, kind="mergesort")


def _unit_interval(x: np.ndarray) -> np.ndarray:
    lo = float(np.min(x))
    hi = float(np.max(x))
    if hi - lo < 1e-12:
        return np.zeros_like(x, dtype=np.float64)
    return ((x - lo) / (hi - lo)).astype(np.float64)


def generate_attributes(
    dataset: ClusteredDataset,
    regime: str,
    n_categories: int = 4096,
    seed: int = 0,
) -> AttributeTable:
    """Assign category / price / timestamp with the requested vector correlation."""
    if regime not in CORRELATION_REGIMES:
        raise ValueError(f"unknown regime {regime}")
    rng = np.random.default_rng(seed + 31 * (CORRELATION_REGIMES.index(regime) + 1))
    n = dataset.n
    n_categories = int(max(16, n_categories))
    labels = dataset.labels

    if regime == "uncorrelated":
        category = rng.integers(0, n_categories, size=n, dtype=np.int32)
        price = rng.random(n)
        timestamp = rng.random(n)
    else:
        # Geometry-aware attributes: a random projection orders vectors so nearby
        # points receive nearby numeric values and category bands.
        axis = rng.normal(size=dataset.dim)
        axis = axis / max(float(np.linalg.norm(axis)), 1e-12)
        score = _unit_interval(dataset.vectors @ axis)
        category = np.clip((score * n_categories).astype(np.int32), 0, n_categories - 1)
        # Keep high cardinality with a light jitter inside a local band.
        band = max(1, n_categories // 64)
        jitter = rng.integers(-band, band + 1, size=n, dtype=np.int32)
        category = np.clip(category + jitter, 0, n_categories - 1)
        price = np.clip(score + rng.normal(0.0, 0.02, size=n), 0.0, 1.0)
        timestamp = np.clip(1.0 - score + rng.normal(0.0, 0.02, size=n), 0.0, 1.0)
        _ = labels  # cluster labels still drive candidate-row selection

    return AttributeTable(
        category=np.ascontiguousarray(category, dtype=np.int32),
        price=np.ascontiguousarray(price, dtype=np.float64),
        timestamp=np.ascontiguousarray(timestamp, dtype=np.float64),
        n_categories=n_categories,
    )


def _categories_for_target(
    attrs: AttributeTable,
    candidate_rows: np.ndarray,
    target: int,
    rng: np.random.Generator,
) -> tuple[int, ...]:
    """Pick category codes whose union is close to `target` rows inside candidate_rows."""
    if candidate_rows.size == 0:
        candidate_rows = np.arange(attrs.n, dtype=np.int32)
    cats = attrs.category[candidate_rows]
    uniq, counts = np.unique(cats, return_counts=True)
    order = rng.permutation(uniq.size)
    chosen: list[int] = []
    have = 0
    for oi in order:
        chosen.append(int(uniq[oi]))
        have += int(counts[oi])
        if have >= target:
            break
    if not chosen:
        chosen = [int(uniq[0])] if uniq.size else [0]
    return tuple(chosen)


def _range_for_target(values: np.ndarray, candidate_rows: np.ndarray, target: int) -> tuple[float, float]:
    pool = values[candidate_rows] if candidate_rows.size else values
    if pool.size == 0:
        return 0.0, 1.0
    target = max(1, min(int(target), int(pool.size)))
    qs = np.sort(pool)
    start = max(0, (qs.size - target) // 2)
    lo = float(qs[start])
    hi = float(qs[min(qs.size - 1, start + target - 1)])
    if hi < lo:
        lo, hi = hi, lo
    return lo, hi


def _range_tail(values: np.ndarray, target: int, high: bool) -> tuple[float, float]:
    target = max(1, min(int(target), int(values.size)))
    qs = np.sort(values)
    if high:
        lo = float(qs[-target])
        hi = float(qs[-1])
    else:
        lo = float(qs[0])
        hi = float(qs[target - 1])
    return lo, hi


_GEOM_CACHE: dict[tuple, dict[str, np.ndarray]] = {}


def _query_distance_table(dataset: ClusteredDataset) -> np.ndarray:
    """Squared distances from every query to every corpus vector, cached per dataset."""
    key = (dataset.seed, dataset.n, dataset.dim, dataset.kind, int(dataset.queries.shape[0]))
    cached = _GEOM_CACHE.get(key)
    if cached is not None and "d2" in cached:
        return cached["d2"]
    q = dataset.queries.astype(np.float32, copy=False)
    v = dataset.vectors.astype(np.float32, copy=False)
    # ||v||^2 + ||q||^2 - 2 q·v, computed as a GEMM for the 50K×384 grid.
    v_norm = np.einsum("ij,ij->i", v, v)
    q_norm = np.einsum("ij,ij->i", q, q)
    d2 = q_norm[:, None] + v_norm[None, :] - 2.0 * (q @ v.T)
    payload = _GEOM_CACHE.setdefault(key, {})
    payload["d2"] = d2.astype(np.float32, copy=False)
    return payload["d2"]


def _query_index(dataset: ClusteredDataset, query: np.ndarray) -> int:
    # Workload queries are dataset.queries rows; fall back to a linear scan.
    for i in range(dataset.queries.shape[0]):
        if dataset.queries[i] is query or np.array_equal(dataset.queries[i], query):
            return i
    return -1


def _query_anchor_row(dataset: ClusteredDataset, query: np.ndarray) -> int:
    qi = _query_index(dataset, query)
    if qi >= 0:
        return int(np.argmin(_query_distance_table(dataset)[qi]))
    d2 = np.einsum("ij,ij->i", dataset.vectors - query, dataset.vectors - query)
    return int(np.argmin(d2))


def _candidate_rows_for_regime(
    dataset: ClusteredDataset,
    regime: str,
    query_cluster: int,
    query: np.ndarray | None = None,
) -> np.ndarray:
    if regime == "uncorrelated":
        return np.arange(dataset.n, dtype=np.int32)
    if query is None:
        order = _cluster_order_by_distance(dataset.centers, query_cluster)
        if regime == "positive":
            chosen = order[: max(1, dataset.n_clusters // 4)]
        else:
            chosen = order[-(max(1, dataset.n_clusters // 2)) :]
        return np.flatnonzero(np.isin(dataset.labels, chosen)).astype(np.int32)
    qi = _query_index(dataset, query)
    if qi >= 0:
        d2 = _query_distance_table(dataset)[qi]
    else:
        diff = dataset.vectors - query
        d2 = np.einsum("ij,ij->i", diff, diff)
    n = dataset.n
    if regime == "positive":
        take = max(1, n // 4)
        pick = np.argpartition(d2, take - 1)[:take]
        return pick.astype(np.int32)
    take = max(1, n // 2)
    pick = np.argpartition(d2, n - take)[-take:]
    return pick.astype(np.int32)


def build_predicate(
    predicate_type: str,
    attrs: AttributeTable,
    dataset: ClusteredDataset,
    regime: str,
    query_cluster: int,
    selectivity: float,
    rng: np.random.Generator,
    query: np.ndarray | None = None,
) -> Predicate:
    target = _target_count(dataset.n, selectivity)
    rows = _candidate_rows_for_regime(dataset, regime, query_cluster, query=query)
    anchor = _query_anchor_row(dataset, query) if query is not None else 0

    if predicate_type == "equality":
        if regime == "adversarial":
            # Categories observed in the query neighborhood are excluded so the
            # match set is drawn from the far side of the corpus.
            near = _candidate_rows_for_regime(dataset, "positive", query_cluster, query=query)
            banned = set(int(c) for c in np.unique(attrs.category[near]))
            far_rows = rows
            values = tuple(
                int(v)
                for v in _categories_for_target(attrs, far_rows, target, rng)
                if int(v) not in banned
            )
            if not values:
                values = _categories_for_target(attrs, far_rows, target, rng)
        else:
            values = _categories_for_target(attrs, rows, target, rng)
        return Eq(attr="category", values=values)

    if predicate_type == "range":
        attr = "price" if (query_cluster % 2 == 0) else "timestamp"
        series = attrs.price if attr == "price" else attrs.timestamp
        if regime == "uncorrelated":
            lo, hi = _range_for_target(series, rows, target)
        elif regime == "positive":
            # Window around the query anchor value.
            qv = float(series[anchor])
            order = np.argsort(np.abs(series - qv), kind="mergesort")
            chosen = series[order[:target]]
            lo, hi = float(np.min(chosen)), float(np.max(chosen))
        else:
            qv = float(series[anchor])
            lo, hi = _range_tail(series, target, high=(qv < 0.5))
        return Range(attr=attr, lo=lo, hi=hi)

    if predicate_type == "compound":
        # (category IN S AND price BETWEEN a AND b) OR timestamp BETWEEN c AND d
        half = max(1, target // 2)
        if regime == "adversarial":
            q_price = float(attrs.price[anchor])
            q_ts = float(attrs.timestamp[anchor])
            values = _categories_for_target(attrs, rows, half, rng)
            plo, phi = _range_tail(attrs.price, max(half, target), high=(q_price < 0.5))
            tlo, thi = _range_tail(attrs.timestamp, half, high=(q_ts < 0.5))
        elif regime == "positive":
            values = _categories_for_target(attrs, rows, half, rng)
            plo, phi = _range_for_target(attrs.price, rows, max(half, target))
            tlo, thi = _range_for_target(attrs.timestamp, rows, half)
        else:
            values = _categories_for_target(attrs, rows, half, rng)
            plo, phi = _range_for_target(attrs.price, rows, max(half, target))
            tlo, thi = _range_for_target(attrs.timestamp, rows, half)
        return Or(
            And(Eq("category", values), Range("price", plo, phi)),
            Range("timestamp", tlo, thi),
        )
    raise ValueError(f"unknown predicate type {predicate_type}")


def _calibrate_predicate(
    pred: Predicate,
    pindex: PredicateIndex,
    attrs: AttributeTable,
    target: int,
) -> Predicate:
    """Nudge equality/range predicates so |A| lands near the requested cardinality."""
    n = attrs.n
    target = max(1, min(target, n))
    ids = pindex.matching_ids(pred)
    if 0.6 * target <= ids.size <= 1.5 * target:
        return pred

    if isinstance(pred, Eq):
        chosen = list(dict.fromkeys(int(v) for v in pred.values))
        acc = pindex.evaluate(pred)
        if ids.size < target:
            unused = [c for c in pindex._cat_postings.keys() if int(c) not in set(chosen)]
            unused.sort(key=lambda c: len(pindex._cat_postings[c]))
            for c in unused:
                post = pindex._cat_postings[c]
                acc = acc.union(post)
                chosen.append(int(c))
                if len(acc) >= target:
                    break
            return Eq(pred.attr, tuple(chosen))
        chosen_sorted = sorted(
            chosen, key=lambda c: len(pindex._cat_postings.get(int(c), [])), reverse=True
        )
        kept: list[int] = []
        have = 0
        for c in reversed(chosen_sorted):
            sz = len(pindex._cat_postings.get(int(c), []))
            if kept and have + sz > target * 1.2:
                continue
            kept.append(int(c))
            have += sz
            if have >= target:
                break
        return Eq(pred.attr, tuple(kept) if kept else tuple(chosen[:1]))

    if isinstance(pred, Range):
        series = attrs.price if pred.attr == "price" else attrs.timestamp
        # Rebuild a BETWEEN window of the requested width around the current midpoint.
        mid = 0.5 * (pred.lo + pred.hi)
        dist = np.abs(series - mid)
        take = min(target, dist.size)
        pick = np.argpartition(dist, take - 1)[:take]
        chosen = series[pick]
        return Range(pred.attr, float(np.min(chosen)), float(np.max(chosen)))

    if isinstance(pred, Or) and isinstance(pred.right, Range):
        # Widen the timestamp OR-arm until the compound match set approaches target.
        series = attrs.timestamp
        lo, hi = float(pred.right.lo), float(pred.right.hi)
        mid = 0.5 * (lo + hi)
        dist = np.abs(series - mid)
        order = np.argpartition(dist, min(n - 1, max(target, 1)))
        # argpartition does not fully sort; widen by taking a prefix of the
        # partitioned near-mid indices, which is enough to hit the target band.
        width = max(1, target // 2)
        best = pred
        while width <= n:
            chosen = series[order[:width]]
            trial = Or(pred.left, Range("timestamp", float(np.min(chosen)), float(np.max(chosen))))
            best = trial
            if len(pindex.evaluate(trial)) >= 0.8 * target:
                return trial
            width = int(width * 1.5) + 1
        return best
    return pred


def generate_predicate_workload(
    dataset: ClusteredDataset,
    regime: str,
    selectivity: float,
    predicate_type: str = "equality",
    n_categories: int | None = None,
    seed: int = 0,
    attrs: AttributeTable | None = None,
    pindex: PredicateIndex | None = None,
) -> FilterWorkload:
    if predicate_type not in PREDICATE_TYPES:
        raise ValueError(f"unknown predicate type {predicate_type}")
    if n_categories is None:
        # High-cardinality categorical attributes: 1K–10K, scaled with N.
        n_categories = int(min(10_000, max(1_000, dataset.n // 10)))
        if dataset.n < 2_000:
            n_categories = int(max(32, dataset.n // 4))
    if attrs is None:
        attrs = generate_attributes(dataset, regime, n_categories=n_categories, seed=seed)
    if pindex is None:
        pindex = PredicateIndex(attrs)
    rng = np.random.default_rng(seed + 101 + 13 * PREDICATE_TYPES.index(predicate_type))
    queries: list[FilterQuery] = []
    for qi in range(dataset.queries.shape[0]):
        qc = int(dataset.query_labels[qi])
        pred = build_predicate(
            predicate_type,
            attrs,
            dataset,
            regime,
            qc,
            selectivity,
            rng,
            query=dataset.queries[qi],
        )
        pred = _calibrate_predicate(pred, pindex, attrs, _target_count(dataset.n, selectivity))
        bitmap = pindex.evaluate(pred)
        ids = bitmap_to_ids(bitmap)
        mask = mask_from_bitmap(dataset.n, bitmap)
        queries.append(
            FilterQuery(
                query=dataset.queries[qi],
                predicate=pred,
                matching_ids=ids,
                matching_mask=mask,
                selectivity=float(ids.size) / float(dataset.n),
                regime=regime,
                predicate_type=predicate_type,
                query_cluster=qc,
            )
        )
    return FilterWorkload(
        dataset=dataset,
        attrs=attrs,
        index=pindex,
        regime=regime,
        selectivity=selectivity,
        predicate_type=predicate_type,
        queries=queries,
    )


def generate_filter_workload(
    dataset: ClusteredDataset,
    regime: str,
    selectivity: float,
    seed: int = 0,
    predicate_type: str = "equality",
) -> FilterWorkload:
    """Default entry: general predicate workload (equality unless specified)."""
    return generate_predicate_workload(
        dataset, regime, selectivity, predicate_type=predicate_type, seed=seed
    )


def nearest_query_ids(
    dataset: ClusteredDataset,
    query: np.ndarray,
    local_k: int,
) -> np.ndarray:
    """Return the `local_k` corpus IDs closest to `query`."""
    qi = _query_index(dataset, query)
    if qi >= 0:
        d2 = _query_distance_table(dataset)[qi]
    else:
        diff = dataset.vectors - query
        d2 = np.einsum("ij,ij->i", diff, diff)
    take = max(1, min(int(local_k), dataset.n))
    if take >= dataset.n:
        return np.arange(dataset.n, dtype=np.int32)
    pick = np.argpartition(d2, take - 1)[:take]
    return pick.astype(np.int32)


def local_match_rate(matching_mask: np.ndarray, neighbor_ids: np.ndarray) -> float:
    if neighbor_ids.size == 0:
        return 0.0
    return float(np.mean(matching_mask[neighbor_ids] != 0))


def default_trap_local_k(n: int) -> int:
    return int(max(200, min(n, int(round(0.01 * n)))))


def generate_extreme_trap_workload(
    dataset: ClusteredDataset,
    selectivity: float,
    seed: int = 0,
    local_k: int | None = None,
    predicate_type: str = "equality",
) -> FilterWorkload:
    """Anti-correlated trap: nearest neighbors almost never match, global s stays high.

    Each query gets its own equality predicate. The closest `local_k` vectors
    (default max(200, 1% of N)) are excluded from the match set so HNSW walks an
    adversarial desert around the query, while the far side of the corpus is
    filled to the requested 15%–25% global selectivity.
    """
    if predicate_type != "equality":
        raise ValueError("extreme trap currently materializes equality predicates")
    if local_k is None:
        local_k = default_trap_local_k(dataset.n)
    rng = np.random.default_rng(seed + 911)
    target = _target_count(dataset.n, selectivity)
    queries: list[FilterQuery] = []
    indexes: list[PredicateIndex] = []
    dummy_attrs = None
    dummy_index = None
    for qi in range(dataset.queries.shape[0]):
        query = dataset.queries[qi]
        near = nearest_query_ids(dataset, query, local_k)
        banned = np.zeros(dataset.n, dtype=bool)
        banned[near] = True
        eligible = np.flatnonzero(~banned).astype(np.int32)
        take = min(target, int(eligible.size))
        chosen = rng.choice(eligible, size=take, replace=False).astype(np.int32)
        category = np.zeros(dataset.n, dtype=np.int32)
        category[chosen] = 1
        attrs = AttributeTable(
            category=np.ascontiguousarray(category, dtype=np.int32),
            price=np.zeros(dataset.n, dtype=np.float64),
            timestamp=np.zeros(dataset.n, dtype=np.float64),
            n_categories=2,
        )
        pindex = PredicateIndex(attrs)
        pred = Eq(attr="category", values=(1,))
        bitmap = pindex.evaluate(pred)
        ids = bitmap_to_ids(bitmap)
        mask = mask_from_bitmap(dataset.n, bitmap)
        queries.append(
            FilterQuery(
                query=query,
                predicate=pred,
                matching_ids=ids,
                matching_mask=mask,
                selectivity=float(ids.size) / float(dataset.n),
                regime=EXTREME_TRAP_REGIME,
                predicate_type=predicate_type,
                query_cluster=int(dataset.query_labels[qi]),
            )
        )
        indexes.append(pindex)
        dummy_attrs = attrs
        dummy_index = pindex
    if dummy_attrs is None or dummy_index is None:
        raise ValueError("extreme trap workload requires at least one query")
    return FilterWorkload(
        dataset=dataset,
        attrs=dummy_attrs,
        index=dummy_index,
        regime=EXTREME_TRAP_REGIME,
        selectivity=selectivity,
        predicate_type=predicate_type,
        queries=queries,
        query_indexes=indexes,
    )


def workload_index_for_query(workload: FilterWorkload, query_i: int) -> PredicateIndex:
    if workload.query_indexes is not None:
        return workload.query_indexes[query_i]
    return workload.index


def mean_matching_cluster_distance(
    dataset: ClusteredDataset, fq: FilterQuery
) -> tuple[float, float]:
    """Return (mean cluster-center distance of matching vectors, of all vectors)."""
    c = dataset.centers[fq.query_cluster]
    if fq.matching_ids.size == 0:
        return float("inf"), float(np.linalg.norm(dataset.centers[dataset.labels] - c, axis=1).mean())
    match_labels = dataset.labels[fq.matching_ids]
    match_d = np.linalg.norm(dataset.centers[match_labels] - c, axis=1).mean()
    all_d = np.linalg.norm(dataset.centers[dataset.labels] - c, axis=1).mean()
    return float(match_d), float(all_d)


