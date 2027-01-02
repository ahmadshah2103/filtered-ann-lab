#!/usr/bin/env python3
"""Export exact v12 scenario vectors, metadata, queries, predicates, and ground truth."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path
from typing import Any

import numpy as np

from filtered_ann_lab.index.quant import pack_sign_bits
from filtered_ann_lab.workloads.scenarios import SCENARIO_NAMES, generate_scenario

MAGIC = b"BVDB12\x00\x00"
VERSION = 1
KIND = {
    "multi_tenant_acl": 0,
    "ecommerce_compound": 1,
    "time_window_drift": 2,
    "multilabel_and_not": 3,
    "geo_compliance": 4,
}


def _pack_str(buf: bytearray, text: str) -> None:
    raw = text.encode("utf-8")
    buf.extend(struct.pack("<I", len(raw)))
    buf.extend(raw)


def _exact_truth(vectors: np.ndarray, query: np.ndarray, ids: np.ndarray, k: int) -> np.ndarray:
    if ids.size == 0:
        return np.full(k, -1, dtype=np.int32)
    delta = vectors[ids] - query.reshape(1, -1)
    dist = np.einsum("ij,ij->i", delta, delta)
    order = np.lexsort((ids, dist))
    take = min(k, int(ids.size))
    out = np.full(k, -1, dtype=np.int32)
    out[:take] = ids[order[:take]]
    return out


def _predicate_payload(scenario: str, pred: dict[str, Any]) -> tuple[list[int], list[float]]:
    if scenario == "multi_tenant_acl":
        groups = [int(g) for g in pred["acl_groups"]]
        ints = [int(pred["tenant_id"]), 1 if pred["deleted"] else 0, *groups]
        return ints, []
    if scenario == "ecommerce_compound":
        ints = [int(pred["category"]), 1 if pred["in_stock"] else 0]
        floats = [float(pred["price_lo"]), float(pred["price_hi"]), float(pred["min_rating"])]
        return ints, floats
    if scenario == "time_window_drift":
        ints = [int(s) for s in pred["sources"]]
        floats = [float(pred["window_days"]), float(pred["now_day"])]
        return ints, floats
    if scenario == "multilabel_and_not":
        not_dep = 1 if pred.get("not_deprecated", True) else 0
        if pred["op"] == "and":
            return [0, not_dep, int(pred["tag_a"]), int(pred["tag_b"])], []
        tags = [int(t) for t in pred["tags"]]
        return [1, not_dep, *tags], []
    if scenario == "geo_compliance":
        regions = [int(r) for r in pred["regions"]]
        ints = [int(pred["doc_type"]), 1 if pred["pii_cleared"] else 0, *regions]
        return ints, []
    raise ValueError(f"unknown scenario {scenario}")


def export_workload(workload, path: Path, k: int = 10) -> dict[str, Any]:
    vectors = np.ascontiguousarray(workload.dataset.vectors, dtype=np.float32)
    n, dim = vectors.shape
    n_words = (dim + 63) // 64
    codes = np.zeros((n, n_words), dtype=np.uint64)
    pack_sign_bits(vectors, codes)
    queries = workload.queries
    buf = bytearray()
    buf.extend(MAGIC)
    buf.extend(
        struct.pack(
            "<IIIIIII",
            VERSION,
            n,
            dim,
            len(queries),
            k,
            n_words,
            KIND[workload.name],
        )
    )
    _pack_str(buf, workload.name)
    buf.extend(vectors.tobytes(order="C"))
    buf.extend(np.ascontiguousarray(codes, dtype="<u8").tobytes(order="C"))

    table = workload.table
    if workload.name == "multi_tenant_acl":
        buf.extend(np.ascontiguousarray(table.tenant_id, dtype="<i4").tobytes())
        buf.extend(np.ascontiguousarray(table.acl_group, dtype="<i4").tobytes())
        buf.extend(np.ascontiguousarray(table.deleted, dtype=np.uint8).tobytes())
    elif workload.name == "ecommerce_compound":
        buf.extend(np.ascontiguousarray(table.category, dtype="<i4").tobytes())
        buf.extend(np.ascontiguousarray(table.price, dtype="<f8").tobytes())
        buf.extend(np.ascontiguousarray(table.in_stock, dtype=np.uint8).tobytes())
        buf.extend(np.ascontiguousarray(table.rating, dtype="<f8").tobytes())
    elif workload.name == "time_window_drift":
        buf.extend(np.ascontiguousarray(table.timestamp_days, dtype="<f8").tobytes())
        buf.extend(np.ascontiguousarray(table.source, dtype="<i4").tobytes())
        buf.extend(struct.pack("<d", float(table.now_day)))
    elif workload.name == "multilabel_and_not":
        buf.extend(struct.pack("<I", int(table.n_tags)))
        buf.extend(np.ascontiguousarray(table.tags, dtype=np.uint8).tobytes())
        buf.extend(np.ascontiguousarray(table.deprecated, dtype=np.uint8).tobytes())
    elif workload.name == "geo_compliance":
        buf.extend(np.ascontiguousarray(table.region, dtype="<i4").tobytes())
        buf.extend(np.ascontiguousarray(table.pii_cleared, dtype=np.uint8).tobytes())
        buf.extend(np.ascontiguousarray(table.doc_type, dtype="<i4").tobytes())
        buf.extend(np.ascontiguousarray(table.compliance_bits, dtype=np.uint8).tobytes())
    else:
        raise ValueError(workload.name)

    truths: list[list[int]] = []
    match_counts: list[int] = []
    for sq in queries:
        q = np.ascontiguousarray(sq.query, dtype=np.float32)
        buf.extend(q.tobytes())
        _pack_str(buf, sq.variant)
        ints, floats = _predicate_payload(workload.name, sq.predicate)
        buf.extend(struct.pack("<I", len(ints)))
        if ints:
            buf.extend(np.asarray(ints, dtype="<i4").tobytes())
        buf.extend(struct.pack("<I", len(floats)))
        if floats:
            buf.extend(np.asarray(floats, dtype="<f8").tobytes())
        ids = np.ascontiguousarray(sq.matching_ids, dtype="<i4")
        buf.extend(struct.pack("<I", int(ids.size)))
        buf.extend(ids.tobytes())
        truth = _exact_truth(vectors, q, ids.astype(np.int32), k)
        buf.extend(truth.astype("<i4").tobytes())
        truths.append([int(x) for x in truth.tolist()])
        match_counts.append(int(ids.size))

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(buf)
    digest = hashlib.sha256(buf).hexdigest()
    meta = {
        "path": str(path),
        "scenario": workload.name,
        "n": int(n),
        "dim": int(dim),
        "n_queries": len(queries),
        "k": k,
        "n_words": int(n_words),
        "bytes": path.stat().st_size,
        "sha256": digest,
        "fp32_bytes": int(vectors.nbytes),
        "binary_code_bytes": int(codes.nbytes),
        "match_counts": match_counts,
        "truths": truths,
        "variants": [sq.variant for sq in queries],
        "config": workload.config,
    }
    return meta


def export_scenario(
    name: str,
    out_dir: Path,
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int,
    k: int = 10,
) -> dict[str, Any]:
    workload = generate_scenario(name, n_vectors, dim, n_queries, seed=seed)
    path = out_dir / f"{name}_n{n_vectors}_d{dim}.bvdb"
    return export_workload(workload, path, k=k)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("data/v13_blood"))
    parser.add_argument("--n", type=int, default=100_000)
    parser.add_argument("--dim", type=int, default=768)
    parser.add_argument("--queries", type=int, default=12)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--scenario", choices=SCENARIO_NAMES, action="append")
    args = parser.parse_args()
    names = tuple(args.scenario) if args.scenario else SCENARIO_NAMES
    args.out_dir.mkdir(parents=True, exist_ok=True)
    metas = []
    for name in names:
        print(f"export {name} N={args.n} D={args.dim}", flush=True)
        metas.append(
            export_scenario(name, args.out_dir, args.n, args.dim, args.queries, args.seed, args.k)
        )
        print(f"  wrote {metas[-1]['path']} ({metas[-1]['bytes']} bytes)", flush=True)
    manifest = args.out_dir / f"manifest_n{args.n}_d{args.dim}.json"
    manifest.write_text(json.dumps(metas, indent=2) + "\n", encoding="utf-8")
    print(f"manifest {manifest}")


if __name__ == "__main__":
    main()
