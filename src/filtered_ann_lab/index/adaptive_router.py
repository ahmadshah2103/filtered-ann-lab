"""Zero-tuning AdaptiveFilteredRouter driven by the v11 Pareto map."""

from __future__ import annotations

from typing import Any

import numpy as np

from filtered_ann_lab.bench.v6 import default_exact_scan_threshold
from filtered_ann_lab.index.hnsw import SearchStats

V12_STATIC_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
    "BudgetQuantHNSW",
)

# v11 Pareto configs at N=100K, k=10. Keys: (dim, k, recall_tier).
# 200K/D=768 uses the optional v11 200K sweep.
V11_PARETO_MAP: dict[tuple[int, int, str], dict[str, Any]] = {
    (768, 10, "0.95"): {
        "winner": "UpfrontQuantExactSIMD",
        "methods": {
            "ExactSIMD": {"name": "exact"},
            "UpfrontQuantExactSIMD": {"name": "rerank_400", "rerank_k": 400},
            "UpfrontSQ4FastScan": {"name": "rerank_20", "rerank_k": 20},
            "MaskSwitchedIVF": {"name": "yield_1024_rerank_40", "yield_budget": 1024, "rerank_k": 40},
            "BudgetQuantHNSW": {
                "name": "ef_200_alpha_0.15_rerank_40",
                "ef_search": 200,
                "work_budget_alpha": 0.15,
                "rerank_k": 40,
            },
        },
    },
    (768, 10, "0.98"): {
        "winner": "UpfrontQuantExactSIMD",
        "methods": {
            "ExactSIMD": {"name": "exact"},
            "UpfrontQuantExactSIMD": {"name": "rerank_1000", "rerank_k": 1000},
            "UpfrontSQ4FastScan": {"name": "rerank_400", "rerank_k": 400},
            "MaskSwitchedIVF": {"name": "yield_1024_rerank_40", "yield_budget": 1024, "rerank_k": 40},
            "BudgetQuantHNSW": {
                "name": "ef_200_alpha_0.15_rerank_40",
                "ef_search": 200,
                "work_budget_alpha": 0.15,
                "rerank_k": 40,
            },
        },
    },
    (1536, 10, "0.95"): {
        "winner": "UpfrontQuantExactSIMD",
        "methods": {
            "ExactSIMD": {"name": "exact"},
            "UpfrontQuantExactSIMD": {"name": "rerank_400", "rerank_k": 400},
            "UpfrontSQ4FastScan": {"name": "rerank_100", "rerank_k": 100},
            "MaskSwitchedIVF": {
                "name": "yield_1024_rerank_160",
                "yield_budget": 1024,
                "rerank_k": 160,
            },
            "BudgetQuantHNSW": {
                "name": "ef_32_alpha_0.35_rerank_40",
                "ef_search": 32,
                "work_budget_alpha": 0.35,
                "rerank_k": 40,
            },
        },
    },
    (1536, 10, "0.98"): {
        "winner": "UpfrontQuantExactSIMD",
        "methods": {
            "ExactSIMD": {"name": "exact"},
            "UpfrontQuantExactSIMD": {"name": "rerank_1000", "rerank_k": 1000},
            "UpfrontSQ4FastScan": {"name": "rerank_100", "rerank_k": 100},
            "MaskSwitchedIVF": {
                "name": "yield_1024_rerank_160",
                "yield_budget": 1024,
                "rerank_k": 160,
            },
            "BudgetQuantHNSW": {
                "name": "ef_32_alpha_0.35_rerank_40",
                "ef_search": 32,
                "work_budget_alpha": 0.35,
                "rerank_k": 40,
            },
        },
    },
}

V11_PARETO_MAP_200K_768: dict[tuple[int, int, str], dict[str, Any]] = {
    (768, 10, "0.95"): {
        "winner": "UpfrontQuantExactSIMD",
        "methods": {
            "ExactSIMD": {"name": "exact"},
            "UpfrontQuantExactSIMD": {"name": "rerank_400", "rerank_k": 400},
            "UpfrontSQ4FastScan": {"name": "rerank_20", "rerank_k": 20},
            "MaskSwitchedIVF": {
                "name": "yield_2048_rerank_160",
                "yield_budget": 2048,
                "rerank_k": 160,
            },
            "BudgetQuantHNSW": {
                "name": "ef_32_alpha_0.15_rerank_40",
                "ef_search": 32,
                "work_budget_alpha": 0.15,
                "rerank_k": 40,
            },
        },
    },
    (768, 10, "0.98"): {
        "winner": "UpfrontQuantExactSIMD",
        "methods": {
            "ExactSIMD": {"name": "exact"},
            "UpfrontQuantExactSIMD": {"name": "rerank_1000", "rerank_k": 1000},
            "UpfrontSQ4FastScan": {"name": "rerank_160", "rerank_k": 160},
            "MaskSwitchedIVF": {
                "name": "yield_2048_rerank_160",
                "yield_budget": 2048,
                "rerank_k": 160,
            },
            "BudgetQuantHNSW": {
                "name": "ef_32_alpha_0.50_rerank_40",
                "ef_search": 32,
                "work_budget_alpha": 0.50,
                "rerank_k": 40,
            },
        },
    },
}


def tier_key(target_recall: float) -> str:
    return f"{float(target_recall):.2f}"


def nearest_mapped_dim(dim: int) -> int:
    dim = int(dim)
    if dim >= 1152:
        return 1536
    return 768


def pareto_entry(
    dim: int,
    k: int,
    target_recall: float,
    n_vectors: int = 100_000,
) -> dict[str, Any]:
    key = (nearest_mapped_dim(dim), 10 if int(k) <= 25 else int(k), tier_key(target_recall))
    # v12 production retrieval is Recall@10; clamp unknown k to the k=10 map.
    lookup = (key[0], 10, key[2] if key[2] in ("0.95", "0.98") else "0.98")
    table = V11_PARETO_MAP_200K_768 if int(n_vectors) >= 150_000 and lookup[0] == 768 else V11_PARETO_MAP
    if lookup not in table:
        lookup = (lookup[0], 10, "0.98")
    return table[lookup]


def exact_scan_cutoff(n_vectors: int, dim: int) -> int:
    """|S| below which FP32 ExactSIMD is cheaper than a quantized scan at this D.

    High-D FP32 scans are bandwidth-heavy, so the cutoff stays well below the
    BudgetQuant exact-scan floor. Tiny tenants (~0.1%) always land here.
    """
    n_vectors = int(n_vectors)
    dim = int(dim)
    floor = default_exact_scan_threshold(n_vectors)
    if dim >= 1536:
        return int(min(floor, max(256, int(round(0.012 * n_vectors)))))
    if dim >= 768:
        return int(min(floor, max(256, int(round(0.020 * n_vectors)))))
    return int(min(floor, max(512, int(round(0.05 * n_vectors)))))


def route_method(
    dim: int,
    k: int,
    n_match: int,
    target_recall: float,
    n_vectors: int = 100_000,
) -> dict[str, Any]:
    """Pick a compiled primitive from (D, k, |S|, target_recall) with no online tuning."""
    n_match = int(n_match)
    k = int(k)
    dim = int(dim)
    target_recall = float(target_recall)
    entry = pareto_entry(dim, k, target_recall, n_vectors=n_vectors)
    cutoff = exact_scan_cutoff(n_vectors, dim)
    reason = "v11_pareto_winner"
    method = str(entry["winner"])
    if k >= 100:
        method = "ExactSIMD"
        reason = "k_ge_100_exact"
    elif n_match <= max(k, cutoff):
        method = "ExactSIMD"
        reason = "small_match_set_exact"
    elif target_recall + 1e-12 >= 0.98 and dim < 256:
        method = "UpfrontSQ4FastScan"
        reason = "low_dim_sq4"
    config = recall_safe_config(
        method,
        dict(entry["methods"].get(method) or {"name": "exact"}),
        target_recall,
        n_match=n_match,
        n_vectors=n_vectors,
    )
    return {
        "method": method,
        "config": config,
        "reason": reason,
        "cutoff": cutoff,
        "pareto_winner": entry["winner"],
        "dim": dim,
        "k": k,
        "n_match": n_match,
        "target_recall": target_recall,
        "n_vectors": int(n_vectors),
    }


def recall_safe_config(
    method_name: str,
    config: dict[str, Any],
    target_recall: float,
    n_match: int | None = None,
    n_vectors: int = 100_000,
) -> dict[str, Any]:
    """Lift frozen v11 shortlists that fail on correlated real-world filters.

    Intra-tenant and other positively correlated match sets need a larger 1-bit
    rerank than the v11 `hard_intrinsic` Pareto point. IVF yield budgets below
    `|A|` also drop recall on those cells, so v12 scores the full match set.
    """
    out = dict(config)
    target_recall = float(target_recall)
    if method_name == "UpfrontQuantExactSIMD":
        floor = 4000 if target_recall + 1e-12 >= 0.95 else 400
        if int(n_vectors) >= 150_000:
            floor = max(floor, 8000)
        out["rerank_k"] = int(max(int(out.get("rerank_k", floor)), floor))
        out["name"] = f"rerank_{out['rerank_k']}"
    elif method_name == "UpfrontSQ4FastScan":
        floor = 400 if target_recall + 1e-12 >= 0.95 else 40
        out["rerank_k"] = int(max(int(out.get("rerank_k", floor)), floor))
        out["name"] = f"rerank_{out['rerank_k']}"
    elif method_name == "MaskSwitchedIVF":
        out["yield_budget"] = 0
        floor = 400 if target_recall + 1e-12 >= 0.95 else 40
        out["rerank_k"] = int(max(int(out.get("rerank_k", floor)), floor))
        out["name"] = f"yield_full_rerank_{out['rerank_k']}"
    elif method_name == "BudgetQuantHNSW":
        out["rerank_k"] = int(max(int(out.get("rerank_k", 400)), 400))
        out["ef_search"] = int(max(int(out.get("ef_search", 100)), 100))
        out["work_budget_alpha"] = float(max(float(out.get("work_budget_alpha", 0.50)), 0.50))
        out["name"] = (
            f"ef_{out['ef_search']}_alpha_{out['work_budget_alpha']:.2f}_rerank_{out['rerank_k']}"
        )
    _ = n_match
    return out


def apply_method_config(method_name: str, method: Any, config: dict[str, Any]) -> None:
    if method_name in ("UpfrontQuantExactSIMD", "UpfrontSQ4FastScan"):
        if "rerank_k" in config:
            method.rerank_k = int(config["rerank_k"])
    elif method_name == "MaskSwitchedIVF":
        if "rerank_k" in config:
            method.rerank_k = int(config["rerank_k"])
        if "yield_budget" in config:
            method.yield_budget = int(config["yield_budget"])
        method.yield_mode = True
    elif method_name == "BudgetQuantHNSW":
        if "ef_search" in config:
            method.ef_search = int(config["ef_search"])
        if "work_budget_alpha" in config:
            method.work_budget_alpha = float(config["work_budget_alpha"])
            method.alpha_lat = float(config["work_budget_alpha"])
        method.calibrate_budget = False
        if "rerank_k" in config:
            method.rerank_k = int(config["rerank_k"])


class AdaptiveFilteredRouter:
    """Dispatch to a compiled v11 primitive using only (D, k, |S|, target_recall)."""

    name = "AdaptiveFilteredRouter"

    def __init__(
        self,
        methods: dict[str, Any],
        *,
        dim: int,
        n_vectors: int,
        k: int = 10,
        target_recall: float = 0.98,
    ) -> None:
        self.methods = methods
        self.dim = int(dim)
        self.n_vectors = int(n_vectors)
        self.k = int(k)
        self.target_recall = float(target_recall)
        self.last_route: dict[str, Any] = {}
        self.route_counts: dict[str, int] = {}

    def set_target(self, *, k: int | None = None, target_recall: float | None = None) -> None:
        if k is not None:
            self.k = int(k)
        if target_recall is not None:
            self.target_recall = float(target_recall)

    def choose(self, n_match: int) -> dict[str, Any]:
        decision = route_method(
            self.dim,
            self.k,
            n_match,
            self.target_recall,
            n_vectors=self.n_vectors,
        )
        self.last_route = decision
        name = decision["method"]
        self.route_counts[name] = int(self.route_counts.get(name, 0) + 1)
        return decision

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int | None = None,
        match_mask: np.ndarray | None = None,
        matching_bitmap=None,
    ):
        ids = np.asarray(matching_ids, dtype=np.int32)
        use_k = self.k if k is None else int(k)
        decision = self.choose(int(ids.size))
        method_name = decision["method"]
        method = self.methods[method_name]
        apply_method_config(method_name, method, decision["config"])
        if ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        if method_name == "BudgetQuantHNSW":
            method.bind_matches(ids, matching_bitmap)
            return method.search(query, k=use_k, predicate=None)
        _ = match_mask
        return method.search(query, ids, k=use_k)

    def nbytes(self) -> int:
        total = 0
        seen = set()
        for method in self.methods.values():
            ident = id(method)
            if ident in seen:
                continue
            seen.add(ident)
            if hasattr(method, "nbytes"):
                total += int(method.nbytes())
            elif hasattr(method, "index_nbytes"):
                total += int(method.index_nbytes())
        return total
