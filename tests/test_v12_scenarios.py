"""v12 columnar filter evaluators, scenario generators, and AdaptiveFilteredRouter."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V12_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v12 import run_v12_benchmark
from filtered_ann_lab.index.adaptive_router import (
    AdaptiveFilteredRouter,
    exact_scan_cutoff,
    pareto_entry,
    route_method,
)
from filtered_ann_lab.workloads.columnar import (
    EcommerceCompoundEvaluator,
    EcommerceTable,
    GeoComplianceEvaluator,
    GeoComplianceTable,
    MultiLabelAndNotEvaluator,
    MultiLabelTable,
    MultiTenantAclEvaluator,
    MultiTenantAclTable,
    TimeWindowDriftEvaluator,
    TimeWindowTable,
)
from filtered_ann_lab.workloads.scenarios import SCENARIO_NAMES, generate_scenario


def test_multi_tenant_acl_evaluator_matches_bruteforce():
    table = MultiTenantAclTable(
        tenant_id=np.array([0, 0, 1, 1, 1, 2], dtype=np.int32),
        acl_group=np.array([1, 2, 1, 3, 1, 2], dtype=np.int32),
        deleted=np.array([0, 0, 0, 1, 0, 0], dtype=np.uint8),
        n_tenants=3,
        n_acl_groups=4,
    )
    ev = MultiTenantAclEvaluator(table)
    got = ev.evaluate(1, (1, 3), deleted=False)
    expect = ev.brute_force(1, (1, 3), deleted=False)
    assert got.matching_ids.tolist() == expect.tolist()
    assert got.matching_ids.tolist() == [2, 4]
    assert ev.nbytes() > 0


def test_ecommerce_compound_evaluator_matches_bruteforce():
    table = EcommerceTable(
        category=np.array([0, 0, 1, 1, 0], dtype=np.int32),
        price=np.array([10.0, 25.0, 12.0, 40.0, 18.0], dtype=np.float64),
        in_stock=np.array([1, 1, 0, 1, 1], dtype=np.uint8),
        rating=np.array([4.5, 3.2, 4.8, 4.1, 4.0], dtype=np.float64),
        n_categories=2,
    )
    ev = EcommerceCompoundEvaluator(table)
    got = ev.evaluate(0, 9.0, 20.0, in_stock=True, min_rating=4.0)
    expect = ev.brute_force(0, 9.0, 20.0, in_stock=True, min_rating=4.0)
    assert got.matching_ids.tolist() == expect.tolist()
    assert got.matching_ids.tolist() == [0, 4]


def test_time_window_evaluator_matches_bruteforce():
    table = TimeWindowTable(
        timestamp_days=np.array([10.0, 280.0, 295.0, 299.0, 250.0], dtype=np.float64),
        source=np.array([0, 1, 1, 2, 1], dtype=np.int32),
        now_day=300.0,
        n_sources=3,
        horizon_days=300.0,
    )
    ev = TimeWindowDriftEvaluator(table)
    got = ev.evaluate(30.0, (1, 2))
    expect = ev.brute_force(30.0, (1, 2))
    assert got.matching_ids.tolist() == expect.tolist()
    assert set(got.matching_ids.tolist()) == {1, 2, 3}


def test_multilabel_and_not_evaluator_matches_bruteforce():
    tags = np.array(
        [
            [1, 1, 0, 0],
            [1, 0, 1, 0],
            [1, 1, 1, 0],
            [0, 1, 1, 1],
            [1, 1, 0, 1],
        ],
        dtype=np.uint8,
    )
    table = MultiLabelTable(
        tags=tags,
        deprecated=np.array([0, 0, 1, 0, 0], dtype=np.uint8),
        n_tags=4,
    )
    ev = MultiLabelAndNotEvaluator(table)
    got_and = ev.evaluate_and(0, 1, exclude_deprecated=True)
    assert got_and.matching_ids.tolist() == ev.brute_force_and(0, 1, True).tolist()
    assert got_and.matching_ids.tolist() == [0, 4]
    got_or = ev.evaluate_or((2, 3), exclude_deprecated=True)
    assert got_or.matching_ids.tolist() == ev.brute_force_or((2, 3), True).tolist()
    assert set(got_or.matching_ids.tolist()) == {1, 3, 4}


def test_geo_compliance_evaluator_matches_bruteforce():
    table = GeoComplianceTable(
        region=np.array([0, 0, 1, 1, 2], dtype=np.int32),
        pii_cleared=np.array([1, 0, 1, 1, 1], dtype=np.uint8),
        doc_type=np.array([0, 0, 0, 1, 0], dtype=np.int32),
        n_regions=3,
        n_doc_types=2,
        compliance_bits=np.array([1, 0, 1, 1, 1], dtype=np.uint8),
    )
    ev = GeoComplianceEvaluator(table)
    got = ev.evaluate((0, 1), 0, pii_cleared=True)
    expect = ev.brute_force((0, 1), 0, pii_cleared=True)
    assert got.matching_ids.tolist() == expect.tolist()
    assert got.matching_ids.tolist() == [0, 2]


def test_scenario_generators_emit_correlated_filters():
    for name in SCENARIO_NAMES:
        wl = generate_scenario(name, n_vectors=400, dim=32, n_queries=6, seed=3)
        assert wl.dataset.n == 400
        assert wl.dataset.dim == 32
        assert len(wl.queries) == 6
        assert wl.variants
        for sq in wl.queries:
            result = sq.evaluate()
            assert result.n_match == sq.n_match
            assert result.matching_ids.size == sq.matching_ids.size
            assert sq.query.shape == (32,)
        sels = [q.selectivity for q in wl.queries]
        assert min(sels) >= 0.0
        assert max(sels) <= 1.0


def test_adaptive_router_uses_v11_map_and_small_match_exact():
    tiny = route_method(768, 10, 80, 0.98, n_vectors=100_000)
    assert tiny["method"] == "ExactSIMD"
    assert tiny["reason"] == "small_match_set_exact"
    large = route_method(768, 10, 25_000, 0.98, n_vectors=100_000)
    assert large["method"] == "UpfrontQuantExactSIMD"
    assert large["config"]["rerank_k"] == 4000
    highd = route_method(1536, 10, 20_000, 0.95, n_vectors=100_000)
    assert highd["method"] == "UpfrontQuantExactSIMD"
    assert highd["config"]["rerank_k"] == 4000
    wide_k = route_method(768, 100, 20_000, 0.98, n_vectors=100_000)
    assert wide_k["method"] == "ExactSIMD"
    big = route_method(768, 10, 47_000, 0.98, n_vectors=200_000)
    assert big["method"] == "UpfrontQuantExactSIMD"
    assert big["config"]["rerank_k"] == 8000
    entry = pareto_entry(768, 10, 0.98, n_vectors=100_000)
    assert entry["winner"] == "UpfrontQuantExactSIMD"
    assert exact_scan_cutoff(100_000, 1536) <= exact_scan_cutoff(100_000, 768)
    assert exact_scan_cutoff(100_000, 768) <= exact_scan_cutoff(100_000, 128)

    class _Dummy:
        def __init__(self, name):
            self.name = name
            self.rerank_k = 40
            self.yield_budget = 0
            self.yield_mode = True
            self.ef_search = 100
            self.work_budget_alpha = 0.5
            self.alpha_lat = 0.5
            self.calibrate_budget = False
            self.engine = type("E", (), {"n": 16})()

        def search(self, query, matching_ids=None, k=10, predicate=None, match_mask=None):
            _ = query, predicate, match_mask
            ids = np.arange(min(k, 3), dtype=np.int32)
            return ids, np.zeros(ids.size), type("S", (), {"dist_evals": 1})()

        def bind_matches(self, ids, bitmap=None):
            _ = ids, bitmap

        def nbytes(self):
            return 8

    methods = {
        "ExactSIMD": _Dummy("ExactSIMD"),
        "UpfrontQuantExactSIMD": _Dummy("UpfrontQuantExactSIMD"),
        "UpfrontSQ4FastScan": _Dummy("UpfrontSQ4FastScan"),
        "MaskSwitchedIVF": _Dummy("MaskSwitchedIVF"),
        "BudgetQuantHNSW": _Dummy("BudgetQuantHNSW"),
    }
    router = AdaptiveFilteredRouter(methods, dim=768, n_vectors=100_000, k=10, target_recall=0.98)
    q = np.zeros(8, dtype=np.float32)
    router.search(q, np.arange(50, dtype=np.int32), k=10)
    assert router.last_route["method"] == "ExactSIMD"
    router.search(q, np.arange(20_000, dtype=np.int32), k=10)
    assert router.last_route["method"] == "UpfrontQuantExactSIMD"
    assert methods["UpfrontQuantExactSIMD"].rerank_k == 4000


def test_v12_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v12_benchmark(
        n_vectors=240,
        dims=(16,),
        scenarios=("multi_tenant_acl", "ecommerce_compound"),
        n_queries=4,
        k=10,
        m=8,
        ef_construction=16,
        ef_search=24,
        seed=2,
        recall_tiers=(0.95, 0.98),
        run_200k_768=False,
    )
    assert results["meta"]["version"] == "v12"
    scale = results["scales"]["n240_d16"]
    assert "multi_tenant_acl" in scale["scenarios"]
    cell = scale["scenarios"]["multi_tenant_acl"]["variants"]
    first = next(iter(cell.values()))
    assert "filter" in first
    assert first["filter"]["p50_ms"] >= 0.0
    methods = first["tiers"]["0.98"]["methods"]
    assert "AdaptiveFilteredRouter" in methods
    assert methods["ExactSIMD"]["min_recall"] >= 0.99
    md = render_report(results)
    assert "v12" in md
    assert "Real-World Scenario Winner Table" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v12", day="20270102"
    )
    assert run_dir.name == "v12_20270102"
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v12"
    assert (run_dir / "scenario_configs.json").is_file()
    assert (run_dir / "winner_table.json").is_file()
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V12_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} >= {
        "ExactSIMD",
        "UpfrontQuantExactSIMD",
        "AdaptiveFilteredRouter",
    }
