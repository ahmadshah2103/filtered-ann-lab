"""v13 Blood snapshot exporter stays aligned with v12 scenario generation."""

from __future__ import annotations

import importlib.util
import struct
from pathlib import Path

import numpy as np

from filtered_ann_lab.workloads.scenarios import generate_scenario

_EXPORT = Path(__file__).resolve().parents[1] / "scripts" / "export_v12_for_blood.py"
_SPEC = importlib.util.spec_from_file_location("export_v12_for_blood", _EXPORT)
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)
MAGIC = _MOD.MAGIC
export_workload = _MOD.export_workload


def test_export_tiny_acl_snapshot_matches_v12_filter(tmp_path: Path):
    workload = generate_scenario("multi_tenant_acl", 400, 32, 6, seed=0)
    path = tmp_path / "acl.bvdb"
    meta = export_workload(workload, path, k=10)
    blob = path.read_bytes()
    assert blob[:8] == MAGIC
    n, dim, n_queries, k = struct.unpack_from("<IIII", blob, 12)
    assert (n, dim, n_queries, k) == (400, 32, 6, 10)
    assert meta["bytes"] == path.stat().st_size
    assert meta["fp32_bytes"] == 400 * 32 * 4
    for sq, n_match, truth in zip(
        workload.queries, meta["match_counts"], meta["truths"], strict=True
    ):
        brute = workload.evaluator.brute_force(
            int(sq.predicate["tenant_id"]),
            tuple(sq.predicate["acl_groups"]),
            deleted=False,
        )
        assert brute.tolist() == sq.matching_ids.tolist()
        assert n_match == int(sq.matching_ids.size)
        assert len(truth) == 10
        if sq.matching_ids.size:
            delta = workload.dataset.vectors[sq.matching_ids] - sq.query.reshape(1, -1)
            dist = np.einsum("ij,ij->i", delta, delta)
            order = np.lexsort((sq.matching_ids, dist))
            expect = sq.matching_ids[order[: min(10, sq.matching_ids.size)]]
            assert truth[: expect.size] == expect.tolist()


def test_export_all_five_scenarios_write_nonzero_files(tmp_path: Path):
    names = (
        "multi_tenant_acl",
        "ecommerce_compound",
        "time_window_drift",
        "multilabel_and_not",
        "geo_compliance",
    )
    for name in names:
        workload = generate_scenario(name, 240, 16, 4, seed=0)
        path = tmp_path / f"{name}.bvdb"
        meta = export_workload(workload, path, k=5)
        assert path.is_file()
        assert meta["bytes"] > meta["fp32_bytes"]
        assert meta["n_queries"] == 4
