"""Five production VectorDB filtered-retrieval scenarios with correlated embeddings."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from filtered_ann_lab.workloads.columnar import (
    EcommerceCompoundEvaluator,
    EcommerceTable,
    EvalResult,
    GeoComplianceEvaluator,
    GeoComplianceTable,
    MultiLabelAndNotEvaluator,
    MultiLabelTable,
    MultiTenantAclEvaluator,
    MultiTenantAclTable,
    TimeWindowDriftEvaluator,
    TimeWindowTable,
)
from filtered_ann_lab.workloads.vectors import ClusteredDataset

SCENARIO_NAMES: tuple[str, ...] = (
    "multi_tenant_acl",
    "ecommerce_compound",
    "time_window_drift",
    "multilabel_and_not",
    "geo_compliance",
)


def _l2_normalize(x: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    norms = np.maximum(norms, 1e-12)
    return (x / norms).astype(np.float32)


def _cluster_std(dim: int) -> float:
    return float(0.12 * np.sqrt(128.0 / float(max(dim, 1))))


def _unit_centers(rng: np.random.Generator, n: int, dim: int) -> np.ndarray:
    return _l2_normalize(rng.normal(size=(n, dim)).astype(np.float32))


def _embed_from_labels(
    rng: np.random.Generator,
    centers: np.ndarray,
    labels: np.ndarray,
    dim: int,
    extra: np.ndarray | None = None,
) -> np.ndarray:
    noise = rng.normal(scale=_cluster_std(dim), size=(labels.shape[0], dim)).astype(np.float32)
    vecs = centers[labels] + noise
    if extra is not None:
        vecs = vecs + extra
    return _l2_normalize(vecs)


def _zipf_sizes(n: int, n_tenants: int, rng: np.random.Generator) -> np.ndarray:
    """Zipf tenant sizes with forced whale 25% / medium 2% / tiny 0.1% bands."""
    n_tenants = int(max(3, n_tenants))
    sizes = np.ones(n_tenants, dtype=np.int32)
    whale = max(1, int(round(0.25 * n)))
    medium = max(1, int(round(0.02 * n)))
    tiny = max(1, int(round(0.001 * n)))
    sizes[0] = whale
    sizes[1] = medium
    n_tiny = int(min(n_tenants - 2, max(4, n_tenants // 5)))
    for i in range(2, 2 + n_tiny):
        sizes[i] = tiny
    remain = int(n - int(sizes.sum()))
    others = list(range(2 + n_tiny, n_tenants))
    if remain < 0:
        # Tiny test corpora: shrink the whale rather than dropping required bands.
        sizes[0] = max(1, sizes[0] + remain)
        remain = int(n - int(sizes.sum()))
    if others and remain > 0:
        ranks = np.arange(1, len(others) + 1, dtype=np.float64)
        weights = 1.0 / np.power(ranks, 1.05)
        weights = weights / weights.sum()
        extra = np.maximum(1, np.round(weights * remain).astype(np.int32))
        extra_delta = int(remain - int(extra.sum()))
        extra[0] = max(1, int(extra[0] + extra_delta))
        for idx, tenant in enumerate(others):
            sizes[tenant] = int(extra[idx])
    elif remain > 0:
        sizes[0] += remain
    # Final exact repair on a mid-size tenant so whale stays near 25%.
    drift = int(n - int(sizes.sum()))
    repair = 1 if n_tenants > 1 else 0
    sizes[repair] = max(1, int(sizes[repair] + drift))
    if int(sizes.sum()) != n:
        sizes[0] += n - int(sizes.sum())
    _ = rng
    return sizes.astype(np.int32)


@dataclass
class ScenarioQuery:
    query: np.ndarray
    variant: str
    matching_ids: np.ndarray
    selectivity: float
    n_match: int
    predicate: dict[str, Any]
    evaluate: Callable[[], EvalResult]


@dataclass
class ScenarioWorkload:
    name: str
    dataset: ClusteredDataset
    evaluator: Any
    table: Any
    queries: list[ScenarioQuery]
    variants: tuple[str, ...]
    config: dict[str, Any] = field(default_factory=dict)

    @property
    def n(self) -> int:
        return self.dataset.n

    @property
    def dim(self) -> int:
        return self.dataset.dim


def _dataset_from_vectors(
    vectors: np.ndarray,
    queries: np.ndarray,
    labels: np.ndarray,
    query_labels: np.ndarray,
    centers: np.ndarray,
    seed: int,
    kind: str,
) -> ClusteredDataset:
    return ClusteredDataset(
        vectors=vectors,
        queries=queries,
        labels=labels.astype(np.int32),
        query_labels=query_labels.astype(np.int32),
        centers=centers,
        n_clusters=int(centers.shape[0]),
        seed=seed,
        kind=kind,
    )


def _query_near(rng: np.random.Generator, vectors: np.ndarray, ids: np.ndarray, dim: int) -> np.ndarray:
    if ids.size == 0:
        anchor = vectors[int(rng.integers(0, vectors.shape[0]))]
    else:
        anchor = vectors[int(ids[int(rng.integers(0, ids.size))])]
    noise = rng.normal(scale=_cluster_std(dim) * 0.65, size=(1, dim)).astype(np.float32)
    return _l2_normalize(anchor.reshape(1, -1) + noise)[0]


def generate_multi_tenant_acl(
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int = 0,
) -> ScenarioWorkload:
    rng = np.random.default_rng(seed + 11)
    n_tenants = int(max(16, min(256, n_vectors // 40)))
    n_acl = 12
    sizes = _zipf_sizes(n_vectors, n_tenants, rng)
    tenant_id = np.empty(n_vectors, dtype=np.int32)
    cursor = 0
    tenant_order = np.arange(n_tenants, dtype=np.int32)
    # Keep whale / medium / tiny identifiable by size after assignment.
    ranked = np.argsort(-sizes)
    for rank, tid in enumerate(ranked):
        take = int(sizes[tid])
        tenant_id[cursor : cursor + take] = int(tid)
        cursor += take
        _ = rank
    if cursor < n_vectors:
        tenant_id[cursor:] = int(ranked[0])
    rng.shuffle(tenant_id)

    # Intra-tenant clustering: each tenant owns 1–4 embedding centers.
    centers_per = np.clip(1 + (sizes / max(int(sizes.max()), 1) * 3).astype(np.int32), 1, 4)
    tenant_centers: list[np.ndarray] = []
    labels = np.empty(n_vectors, dtype=np.int32)
    center_list = []
    cid = 0
    for tid in range(n_tenants):
        k = int(centers_per[tid])
        local = _unit_centers(rng, k, dim)
        tenant_centers.append(local)
        members = np.flatnonzero(tenant_id == tid)
        local_labels = rng.integers(0, k, size=members.size, dtype=np.int32)
        labels[members] = cid + local_labels
        for row in local:
            center_list.append(row)
        cid += k
    centers = np.stack(center_list, axis=0)
    vectors = _embed_from_labels(rng, centers, labels, dim)

    acl_group = rng.integers(0, n_acl, size=n_vectors, dtype=np.int32)
    # Tenants concentrate on 2–4 ACL groups.
    for tid in range(n_tenants):
        members = np.flatnonzero(tenant_id == tid)
        home = rng.choice(n_acl, size=min(3, n_acl), replace=False)
        pick = rng.choice(home, size=members.size)
        acl_group[members] = pick.astype(np.int32)
    deleted = (rng.random(n_vectors) < 0.05).astype(np.uint8)

    table = MultiTenantAclTable(
        tenant_id=np.ascontiguousarray(tenant_id),
        acl_group=np.ascontiguousarray(acl_group),
        deleted=np.ascontiguousarray(deleted),
        n_tenants=n_tenants,
        n_acl_groups=n_acl,
    )
    evaluator = MultiTenantAclEvaluator(table)

    counts = np.bincount(tenant_id, minlength=n_tenants)
    whale = int(np.argmax(counts))
    remaining = [i for i in range(n_tenants) if i != whale]
    medium = int(min(remaining, key=lambda i: abs(int(counts[i]) - int(round(0.02 * n_vectors)))))
    tiny_pool = [i for i in remaining if i != medium]
    tiny = int(min(tiny_pool, key=lambda i: abs(int(counts[i]) - max(1, int(round(0.001 * n_vectors))))))

    variants = (
        ("tiny_0.1pct", tiny),
        ("medium_2pct", medium),
        ("whale_25pct", whale),
    )
    queries: list[ScenarioQuery] = []
    q_per = max(1, n_queries // len(variants))
    extra = n_queries - q_per * len(variants)
    q_labels = []
    q_vecs = []
    for vi, (vname, tid) in enumerate(variants):
        n_q = q_per + (1 if vi < extra else 0)
        groups = tuple(int(g) for g in np.unique(acl_group[tenant_id == tid]))
        if not groups:
            groups = (0,)
        pred = {"tenant_id": int(tid), "acl_groups": groups, "deleted": False}
        result = evaluator.evaluate(int(tid), groups, deleted=False)
        for _ in range(n_q):
            q = _query_near(rng, vectors, result.matching_ids, dim)
            q_vecs.append(q)
            q_labels.append(int(labels[result.matching_ids[0]]) if result.n_match else 0)

            def _eval(tid=tid, groups=groups, evaluator=evaluator):
                return evaluator.evaluate(int(tid), groups, deleted=False)

            queries.append(
                ScenarioQuery(
                    query=q,
                    variant=vname,
                    matching_ids=result.matching_ids,
                    selectivity=result.selectivity,
                    n_match=result.n_match,
                    predicate=pred,
                    evaluate=_eval,
                )
            )
    dataset = _dataset_from_vectors(
        vectors,
        np.stack(q_vecs, axis=0),
        labels,
        np.asarray(q_labels, dtype=np.int32),
        centers,
        seed,
        "multi_tenant_acl",
    )
    _ = tenant_order
    return ScenarioWorkload(
        name="multi_tenant_acl",
        dataset=dataset,
        evaluator=evaluator,
        table=table,
        queries=queries,
        variants=tuple(v[0] for v in variants),
        config={
            "n_tenants": n_tenants,
            "n_acl_groups": n_acl,
            "whale_tenant": whale,
            "medium_tenant": medium,
            "tiny_tenant": tiny,
            "whale_size": int(counts[whale]),
            "medium_size": int(counts[medium]),
            "tiny_size": int(counts[tiny]),
            "deleted_rate": 0.05,
            "filter": "tenant_id = T AND acl_group IN (...) AND deleted = false",
        },
    )


def generate_ecommerce_compound(
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int = 0,
) -> ScenarioWorkload:
    rng = np.random.default_rng(seed + 23)
    n_categories = int(max(8, min(20, max(8, n_vectors // 5000))))
    n_sub = 4
    cat_centers = _unit_centers(rng, n_categories, dim)
    sub_offsets = rng.normal(scale=_cluster_std(dim) * 0.55, size=(n_categories, n_sub, dim)).astype(
        np.float32
    )
    category = rng.integers(0, n_categories, size=n_vectors, dtype=np.int32)
    sub = rng.integers(0, n_sub, size=n_vectors, dtype=np.int32)
    labels = category * n_sub + sub
    centers = (cat_centers[:, None, :] + sub_offsets).reshape(n_categories * n_sub, dim)
    centers = _l2_normalize(centers)
    vectors = _embed_from_labels(rng, centers, labels, dim)
    # Price correlates loosely with sub-cluster: higher sub-id → higher price.
    price = np.clip(
        10.0 + 18.0 * sub.astype(np.float64) + rng.normal(0.0, 6.0, size=n_vectors),
        1.0,
        120.0,
    )
    in_stock = (rng.random(n_vectors) < 0.82).astype(np.uint8)
    rating = np.clip(rng.normal(3.7, 0.7, size=n_vectors), 1.0, 5.0)

    table = EcommerceTable(
        category=np.ascontiguousarray(category),
        price=np.ascontiguousarray(price, dtype=np.float64),
        in_stock=np.ascontiguousarray(in_stock),
        rating=np.ascontiguousarray(rating, dtype=np.float64),
        n_categories=n_categories,
    )
    evaluator = EcommerceCompoundEvaluator(table)

    # Three compound windows: tight / mid / wide price bands.
    bands = (
        ("tight_range", 0.20),
        ("mid_range", 0.45),
        ("wide_range", 0.85),
    )
    queries: list[ScenarioQuery] = []
    q_vecs = []
    q_labels = []
    q_per = max(1, n_queries // len(bands))
    extra = n_queries - q_per * len(bands)
    cat_counts = np.bincount(category, minlength=n_categories)
    popular = np.argsort(-cat_counts)
    for bi, (vname, width) in enumerate(bands):
        cat = int(popular[bi % popular.size])
        cat_prices = price[category == cat]
        lo_q = 0.5 - width / 2.0
        hi_q = 0.5 + width / 2.0
        plo = float(np.quantile(cat_prices, max(0.0, lo_q)))
        phi = float(np.quantile(cat_prices, min(1.0, hi_q)))
        pred = {
            "category": cat,
            "price_lo": plo,
            "price_hi": phi,
            "in_stock": True,
            "min_rating": 4.0,
        }
        result = evaluator.evaluate(cat, plo, phi, in_stock=True, min_rating=4.0)
        n_q = q_per + (1 if bi < extra else 0)
        for _ in range(n_q):
            q = _query_near(rng, vectors, result.matching_ids, dim)
            q_vecs.append(q)
            q_labels.append(int(labels[result.matching_ids[0]]) if result.n_match else 0)

            def _eval(cat=cat, plo=plo, phi=phi, evaluator=evaluator):
                return evaluator.evaluate(cat, plo, phi, in_stock=True, min_rating=4.0)

            queries.append(
                ScenarioQuery(
                    query=q,
                    variant=vname,
                    matching_ids=result.matching_ids,
                    selectivity=result.selectivity,
                    n_match=result.n_match,
                    predicate=pred,
                    evaluate=_eval,
                )
            )
    dataset = _dataset_from_vectors(
        vectors,
        np.stack(q_vecs, axis=0),
        labels,
        np.asarray(q_labels, dtype=np.int32),
        centers,
        seed,
        "ecommerce_compound",
    )
    return ScenarioWorkload(
        name="ecommerce_compound",
        dataset=dataset,
        evaluator=evaluator,
        table=table,
        queries=queries,
        variants=tuple(b[0] for b in bands),
        config={
            "n_categories": n_categories,
            "n_subclusters": n_sub,
            "in_stock_rate": 0.82,
            "filter": "category = X AND price BETWEEN [low, high] AND in_stock = true AND rating >= 4.0",
        },
    )


def generate_time_window_drift(
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int = 0,
) -> ScenarioWorkload:
    rng = np.random.default_rng(seed + 37)
    horizon = 300.0
    now_day = horizon
    n_sources = 10
    n_topics = int(max(8, min(64, round(np.sqrt(n_vectors)))))
    timestamp = rng.random(n_vectors) * horizon
    source = rng.integers(0, n_sources, size=n_vectors, dtype=np.int32)
    topic = rng.integers(0, n_topics, size=n_vectors, dtype=np.int32)
    centers = _unit_centers(rng, n_topics, dim)
    drift = rng.normal(size=dim).astype(np.float32)
    drift = drift / max(float(np.linalg.norm(drift)), 1e-12)
    # Newer documents shift along a shared temporal axis.
    age = ((now_day - timestamp) / horizon).astype(np.float32)
    extra = ((1.0 - age)[:, None] * 0.35 * drift[None, :]).astype(np.float32)
    vectors = _embed_from_labels(rng, centers, topic, dim, extra=extra)

    table = TimeWindowTable(
        timestamp_days=np.ascontiguousarray(timestamp, dtype=np.float64),
        source=np.ascontiguousarray(source),
        now_day=now_day,
        n_sources=n_sources,
        horizon_days=horizon,
    )
    evaluator = TimeWindowDriftEvaluator(table)
    windows = (("7d", 7.0), ("30d", 30.0), ("90d", 90.0))
    source_sets = {
        "7d": tuple(range(9)),
        "30d": tuple(range(9)),
        "90d": tuple(range(n_sources)),
    }
    queries: list[ScenarioQuery] = []
    q_vecs = []
    q_labels = []
    q_per = max(1, n_queries // len(windows))
    extra_q = n_queries - q_per * len(windows)
    for wi, (vname, days) in enumerate(windows):
        sources = source_sets[vname]
        pred = {"window_days": days, "sources": sources, "now_day": now_day}
        result = evaluator.evaluate(days, sources)
        n_q = q_per + (1 if wi < extra_q else 0)
        for _ in range(n_q):
            q = _query_near(rng, vectors, result.matching_ids, dim)
            q_vecs.append(q)
            q_labels.append(int(topic[result.matching_ids[0]]) if result.n_match else 0)

            def _eval(days=days, sources=sources, evaluator=evaluator):
                return evaluator.evaluate(days, sources)

            queries.append(
                ScenarioQuery(
                    query=q,
                    variant=vname,
                    matching_ids=result.matching_ids,
                    selectivity=result.selectivity,
                    n_match=result.n_match,
                    predicate=pred,
                    evaluate=_eval,
                )
            )
    dataset = _dataset_from_vectors(
        vectors,
        np.stack(q_vecs, axis=0),
        topic,
        np.asarray(q_labels, dtype=np.int32),
        centers,
        seed,
        "time_window_drift",
    )
    return ScenarioWorkload(
        name="time_window_drift",
        dataset=dataset,
        evaluator=evaluator,
        table=table,
        queries=queries,
        variants=tuple(w[0] for w in windows),
        config={
            "horizon_days": horizon,
            "now_day": now_day,
            "n_sources": n_sources,
            "windows": {"7d": 7.0, "30d": 30.0, "90d": 90.0},
            "target_selectivity": {"7d": 0.02, "30d": 0.10, "90d": 0.30},
            "filter": "timestamp >= now - window AND source IN (...)",
            "temporal_drift": True,
        },
    )


def generate_multilabel_and_not(
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int = 0,
) -> ScenarioWorkload:
    rng = np.random.default_rng(seed + 41)
    n_tags = 32
    n_topics = int(max(8, min(64, round(np.sqrt(n_vectors)))))
    topic = rng.integers(0, n_topics, size=n_vectors, dtype=np.int32)
    centers = _unit_centers(rng, n_topics, dim)
    vectors = _embed_from_labels(rng, centers, topic, dim)
    tags = np.zeros((n_vectors, n_tags), dtype=np.uint8)
    # Topic-correlated tags plus a few sparse conjunction pairs.
    for i in range(n_vectors):
        home = int(topic[i]) % n_tags
        tags[i, home] = 1
        extra = rng.choice(n_tags, size=int(rng.integers(1, 3)), replace=False)
        tags[i, extra] = 1
    # Force two sparse pair frequencies near 0.2% and 5%.
    pair_rare = (0, 1)
    pair_mid = (2, 3)
    tags[:, pair_rare[0]] = 0
    tags[:, pair_rare[1]] = 0
    rare_n = max(2, int(round(0.002 * n_vectors)))
    mid_n = max(4, int(round(0.04 * n_vectors)))
    rare_ids = rng.choice(n_vectors, size=rare_n, replace=False)
    mid_ids = rng.choice(n_vectors, size=mid_n, replace=False)
    tags[rare_ids, pair_rare[0]] = 1
    tags[rare_ids, pair_rare[1]] = 1
    tags[mid_ids, pair_mid[0]] = 1
    tags[mid_ids, pair_mid[1]] = 1
    deprecated = (rng.random(n_vectors) < 0.08).astype(np.uint8)

    table = MultiLabelTable(
        tags=np.ascontiguousarray(tags),
        deprecated=np.ascontiguousarray(deprecated),
        n_tags=n_tags,
    )
    evaluator = MultiLabelAndNotEvaluator(table)
    or_small = (4, 5)
    or_wide = (6, 7, 8, 9, 10, 11, 12)
    variants = (
        ("and_sparse_rare", "and", pair_rare),
        ("and_sparse_mid", "and", pair_mid),
        ("or_broad_15", "or", or_small),
        ("or_broad_40", "or", or_wide),
    )
    queries: list[ScenarioQuery] = []
    q_vecs = []
    q_labels = []
    q_per = max(1, n_queries // len(variants))
    extra = n_queries - q_per * len(variants)
    for vi, (vname, kind, spec) in enumerate(variants):
        if kind == "and":
            result = evaluator.evaluate_and(int(spec[0]), int(spec[1]), exclude_deprecated=True)
            pred = {"op": "and", "tag_a": int(spec[0]), "tag_b": int(spec[1]), "not_deprecated": True}

            def _eval(spec=spec, evaluator=evaluator):
                return evaluator.evaluate_and(int(spec[0]), int(spec[1]), exclude_deprecated=True)

        else:
            tags_t = tuple(int(t) for t in spec)
            result = evaluator.evaluate_or(tags_t, exclude_deprecated=True)
            pred = {"op": "or", "tags": tags_t, "not_deprecated": True}

            def _eval(tags_t=tags_t, evaluator=evaluator):
                return evaluator.evaluate_or(tags_t, exclude_deprecated=True)

        n_q = q_per + (1 if vi < extra else 0)
        for _ in range(n_q):
            q = _query_near(rng, vectors, result.matching_ids, dim)
            q_vecs.append(q)
            q_labels.append(int(topic[result.matching_ids[0]]) if result.n_match else 0)
            queries.append(
                ScenarioQuery(
                    query=q,
                    variant=vname,
                    matching_ids=result.matching_ids,
                    selectivity=result.selectivity,
                    n_match=result.n_match,
                    predicate=pred,
                    evaluate=_eval,
                )
            )
    dataset = _dataset_from_vectors(
        vectors,
        np.stack(q_vecs, axis=0),
        topic,
        np.asarray(q_labels, dtype=np.int32),
        centers,
        seed,
        "multilabel_and_not",
    )
    return ScenarioWorkload(
        name="multilabel_and_not",
        dataset=dataset,
        evaluator=evaluator,
        table=table,
        queries=queries,
        variants=tuple(v[0] for v in variants),
        config={
            "n_tags": n_tags,
            "deprecated_rate": 0.08,
            "filter_and": "tag_a IN tags AND tag_b IN tags AND NOT deprecated",
            "filter_or": "tag IN (...) AND NOT deprecated",
        },
    )


def generate_geo_compliance(
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int = 0,
) -> ScenarioWorkload:
    rng = np.random.default_rng(seed + 53)
    n_regions = 8
    n_doc_types = 6
    region = rng.integers(0, n_regions, size=n_vectors, dtype=np.int32)
    # Strong regional clusters: region id is the embedding label.
    centers = _unit_centers(rng, n_regions, dim)
    vectors = _embed_from_labels(rng, centers, region, dim)
    pii_cleared = (rng.random(n_vectors) < 0.72).astype(np.uint8)
    doc_type = rng.integers(0, n_doc_types, size=n_vectors, dtype=np.int32)
    # Compliance bitmask: bit0 = pii_cleared, bit1 = regional residency, bit2 = retention_ok.
    residency = np.ones(n_vectors, dtype=np.uint8)
    retention = (rng.random(n_vectors) < 0.90).astype(np.uint8)
    compliance = (pii_cleared | (residency << 1) | (retention << 2)).astype(np.uint8)

    table = GeoComplianceTable(
        region=np.ascontiguousarray(region),
        pii_cleared=np.ascontiguousarray(pii_cleared),
        doc_type=np.ascontiguousarray(doc_type),
        n_regions=n_regions,
        n_doc_types=n_doc_types,
        compliance_bits=np.ascontiguousarray(compliance),
    )
    evaluator = GeoComplianceEvaluator(table)
    variants = (
        ("single_region", (0,), 0),
        ("neighbor_regions", (1, 2), 1),
        ("bloc_regions", (3, 4, 5), 2),
    )
    queries: list[ScenarioQuery] = []
    q_vecs = []
    q_labels = []
    q_per = max(1, n_queries // len(variants))
    extra = n_queries - q_per * len(variants)
    for vi, (vname, regions, dtype) in enumerate(variants):
        result = evaluator.evaluate(regions, dtype, pii_cleared=True)
        pred = {"regions": regions, "doc_type": dtype, "pii_cleared": True}

        def _eval(regions=regions, dtype=dtype, evaluator=evaluator):
            return evaluator.evaluate(regions, dtype, pii_cleared=True)

        n_q = q_per + (1 if vi < extra else 0)
        for _ in range(n_q):
            q = _query_near(rng, vectors, result.matching_ids, dim)
            q_vecs.append(q)
            q_labels.append(int(regions[0]))
            queries.append(
                ScenarioQuery(
                    query=q,
                    variant=vname,
                    matching_ids=result.matching_ids,
                    selectivity=result.selectivity,
                    n_match=result.n_match,
                    predicate=pred,
                    evaluate=_eval,
                )
            )
    dataset = _dataset_from_vectors(
        vectors,
        np.stack(q_vecs, axis=0),
        region,
        np.asarray(q_labels, dtype=np.int32),
        centers,
        seed,
        "geo_compliance",
    )
    return ScenarioWorkload(
        name="geo_compliance",
        dataset=dataset,
        evaluator=evaluator,
        table=table,
        queries=queries,
        variants=tuple(v[0] for v in variants),
        config={
            "n_regions": n_regions,
            "n_doc_types": n_doc_types,
            "pii_cleared_rate": 0.72,
            "filter": "region IN (...) AND pii_cleared = true AND doc_type = X",
        },
    )


GENERATORS = {
    "multi_tenant_acl": generate_multi_tenant_acl,
    "ecommerce_compound": generate_ecommerce_compound,
    "time_window_drift": generate_time_window_drift,
    "multilabel_and_not": generate_multilabel_and_not,
    "geo_compliance": generate_geo_compliance,
}


def generate_scenario(
    name: str,
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int = 0,
) -> ScenarioWorkload:
    if name not in GENERATORS:
        raise ValueError(f"unknown scenario {name}")
    return GENERATORS[name](n_vectors, dim, n_queries, seed=seed)
