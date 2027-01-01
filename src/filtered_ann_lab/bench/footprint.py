"""CPU-time helpers and on-disk index serialization accounting."""

from __future__ import annotations

import io
import time
import zlib
from typing import Any

import numpy as np

from filtered_ann_lab.workloads.predicates import PredicateIndex

STORAGE_COMPONENTS = (
    "hnsw_graph",
    "fp32_vectors",
    "roaring_predicate_index",
    "quant_1bit_sidecar",
    "anchor_atlas",
    "ivf_lists",
)


def time_call_cpu(fn):
    """Return (result, wall_seconds, cpu_seconds) using perf_counter + process_time."""
    wall0 = time.perf_counter()
    cpu0 = time.process_time()
    out = fn()
    cpu1 = time.process_time()
    wall1 = time.perf_counter()
    return out, wall1 - wall0, cpu1 - cpu0


def cpu_percentiles_ms(cpu_seconds: list[float]) -> tuple[float, float, float]:
    if not cpu_seconds:
        return 0.0, 0.0, 0.0
    arr = np.asarray(cpu_seconds, dtype=np.float64) * 1000.0
    return (
        float(np.percentile(arr, 50)),
        float(np.percentile(arr, 99)),
        float(np.mean(arr)),
    )


def _npz_nbytes(arrays: dict[str, np.ndarray], compressed: bool) -> int:
    buf = io.BytesIO()
    if compressed:
        np.savez_compressed(buf, **arrays)
    else:
        np.savez(buf, **arrays)
    return int(len(buf.getvalue()))


def _blob_nbytes(payload: bytes, compressed: bool) -> int:
    data = zlib.compress(payload, level=6) if compressed else payload
    return int(len(data))


def serialize_hnsw_graph(index, compressed: bool) -> int:
    arrays = {
        "neigh0": np.ascontiguousarray(index.neigh0),
        "deg0": np.ascontiguousarray(index.deg0),
        "neigh_u": np.ascontiguousarray(index.neigh_u),
        "deg_u": np.ascontiguousarray(index.deg_u),
        "levels": np.ascontiguousarray(index.levels),
        "entry_point": np.asarray([index.entry_point], dtype=np.int32),
        "max_level": np.asarray([index.max_level], dtype=np.int32),
    }
    return _npz_nbytes(arrays, compressed)


def serialize_fp32_vectors(vectors: np.ndarray, compressed: bool) -> int:
    return _npz_nbytes({"vectors": np.ascontiguousarray(vectors, dtype=np.float32)}, compressed)


def serialize_predicate_index(pindex: PredicateIndex, compressed: bool) -> int:
    arrays = {
        "category": np.ascontiguousarray(pindex.attrs.category),
        "price": np.ascontiguousarray(pindex.attrs.price),
        "timestamp": np.ascontiguousarray(pindex.attrs.timestamp),
        "price_order": np.ascontiguousarray(pindex._price_order),
        "ts_order": np.ascontiguousarray(pindex._ts_order),
    }
    total = _npz_nbytes(arrays, compressed)
    for cat in sorted(pindex._cat_postings):
        total += _blob_nbytes(pindex._cat_postings[cat].serialize(), compressed)
        total += 4  # category key
    return int(total)


def serialize_sidecar(sidecar, compressed: bool) -> int:
    if sidecar is None:
        return 0
    arrays = {"packed": np.ascontiguousarray(sidecar.packed)}
    if getattr(sidecar, "vmin", None) is not None:
        arrays["vmin"] = np.ascontiguousarray(sidecar.vmin)
        arrays["scale"] = np.ascontiguousarray(sidecar.scale)
    return _npz_nbytes(arrays, compressed)


def serialize_atlas(atlas, compressed: bool) -> int:
    if atlas is None:
        return 0
    arrays = {
        "centroids": np.ascontiguousarray(atlas.centroids),
        "centroid_norms": np.ascontiguousarray(atlas.centroid_norms),
    }
    total = _npz_nbytes(arrays, compressed)
    for bitmap in atlas.bitmaps:
        total += _blob_nbytes(bitmap.serialize(), compressed)
    return int(total)


def measure_component_storage(
    index,
    *,
    predicate_index: PredicateIndex | None = None,
    sidecar=None,
    atlas=None,
) -> dict[str, dict[str, int]]:
    """Serialize each component to raw np.savez / zlib bytes and compressed bytes."""
    components = {
        "hnsw_graph": {
            "raw_bytes": serialize_hnsw_graph(index, compressed=False),
            "compressed_bytes": serialize_hnsw_graph(index, compressed=True),
        },
        "fp32_vectors": {
            "raw_bytes": serialize_fp32_vectors(index.vectors, compressed=False),
            "compressed_bytes": serialize_fp32_vectors(index.vectors, compressed=True),
        },
        "roaring_predicate_index": {
            "raw_bytes": serialize_predicate_index(predicate_index, compressed=False)
            if predicate_index is not None
            else 0,
            "compressed_bytes": serialize_predicate_index(predicate_index, compressed=True)
            if predicate_index is not None
            else 0,
        },
        "quant_1bit_sidecar": {
            "raw_bytes": serialize_sidecar(sidecar, compressed=False),
            "compressed_bytes": serialize_sidecar(sidecar, compressed=True),
        },
        "anchor_atlas": {
            "raw_bytes": serialize_atlas(atlas, compressed=False),
            "compressed_bytes": serialize_atlas(atlas, compressed=True),
        },
        "ivf_lists": {"raw_bytes": 0, "compressed_bytes": 0},
    }
    return components


def _sum_components(components: dict[str, dict[str, int]], names: tuple[str, ...], key: str) -> int:
    return int(sum(int(components[name][key]) for name in names))


def method_storage_footprint(
    components: dict[str, dict[str, int]],
    method: str,
) -> dict[str, Any]:
    """On-disk bytes for one method, plus ratios vs plain HNSW and vs FP32 vectors."""
    if method == "ExactSIMD":
        names = ("fp32_vectors", "roaring_predicate_index")
    elif method in ("BitsetHNSW", "RACORN1", "UpfrontOnly"):
        names = ("hnsw_graph", "fp32_vectors", "roaring_predicate_index")
    elif method in (
        "WaldSPRT",
        "NaiveWindow",
        "BudgetOnly",
        "AtlasAdaptiveHNSW+QuantCutover",
        "AtlasBudgetQuantHNSW",
    ):
        names = (
            "hnsw_graph",
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
            "anchor_atlas",
        )
    elif method in ("BudgetQuantHNSW", "QuantGraphBudgetHNSW"):
        names = (
            "hnsw_graph",
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
        )
    elif method == "UpfrontQuantExactSIMD":
        names = (
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
        )
    else:
        names = ("hnsw_graph", "fp32_vectors")
    raw = _sum_components(components, names, "raw_bytes")
    compressed = _sum_components(components, names, "compressed_bytes")
    plain_raw = _sum_components(components, ("hnsw_graph", "fp32_vectors"), "raw_bytes")
    plain_comp = _sum_components(components, ("hnsw_graph", "fp32_vectors"), "compressed_bytes")
    vec_raw = int(components["fp32_vectors"]["raw_bytes"])
    vec_comp = int(components["fp32_vectors"]["compressed_bytes"])
    return {
        "components": list(names),
        "raw_bytes": raw,
        "compressed_bytes": compressed,
        "ratio_vs_plain_hnsw_raw": raw / max(plain_raw, 1),
        "ratio_vs_plain_hnsw_compressed": compressed / max(plain_comp, 1),
        "ratio_vs_fp32_raw": raw / max(vec_raw, 1),
        "ratio_vs_fp32_compressed": compressed / max(vec_comp, 1),
    }


def storage_block_for_methods(
    index,
    methods: tuple[str, ...] | list[str],
    *,
    predicate_index: PredicateIndex | None = None,
    sidecar=None,
    atlas=None,
) -> dict[str, Any]:
    components = measure_component_storage(
        index, predicate_index=predicate_index, sidecar=sidecar, atlas=atlas
    )
    by_method = {name: method_storage_footprint(components, name) for name in methods}
    return {
        "components": components,
        "by_method": by_method,
        "plain_hnsw_raw_bytes": _sum_components(
            components, ("hnsw_graph", "fp32_vectors"), "raw_bytes"
        ),
        "plain_hnsw_compressed_bytes": _sum_components(
            components, ("hnsw_graph", "fp32_vectors"), "compressed_bytes"
        ),
        "fp32_raw_bytes": int(components["fp32_vectors"]["raw_bytes"]),
        "fp32_compressed_bytes": int(components["fp32_vectors"]["compressed_bytes"]),
    }


__all__ = [
    "STORAGE_COMPONENTS",
    "cpu_percentiles_ms",
    "measure_component_storage",
    "method_storage_footprint",
    "serialize_atlas",
    "serialize_fp32_vectors",
    "serialize_hnsw_graph",
    "serialize_predicate_index",
    "serialize_sidecar",
    "storage_block_for_methods",
    "time_call_cpu",
]
