#!/usr/bin/env python3
"""Generate paper tables, macros, and figures from immutable benchmark archives.

Every numeric cell written under ``paper/tables/`` and every point drawn in
``paper/figures/`` is loaded from:

- ``benchmarks/runs/v14_public_external_20270102/``
- ``benchmarks/runs/v12_20270102/``
- ``benchmarks/runs/v13_blood_vdb_20270102/``

The script never downloads datasets and never invents measurements.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "benchmarks" / "runs"
V14_DIR = RUNS / "v14_public_external_20270102"
V12_DIR = RUNS / "v12_20270102"
V13_DIR = RUNS / "v13_blood_vdb_20270102"
DEFAULT_PAPER = ROOT / "paper"

RECALL_FLOOR = 0.98
DBPEDIA = "dbpedia-openai3-large-1536-100k"
YFCC = "yfcc-100k-filtered"

# Okabe-Ito colorblind-safe palette.
OKABE = {
    "ExactSIMD": "#0072B2",
    "UpfrontQuantExactSIMD": "#E69F00",
    "UpfrontSQ4FastScan": "#009E73",
    "MaskSwitchedIVF": "#56B4E9",
    "AdaptiveFilteredRouter": "#D55E00",
    "FAISS-Flat-IDSelector": "#000000",
    "FAISS-IVF-IDSelector-nprobe32": "#CC79A7",
    "FAISS-IVF-IDSelector-nprobe64": "#882255",
    "FAISS-HNSW-IDSelector": "#F0E442",
    "hnswlib-filter": "#999999",
    "usearch-overfetch-filter": "#44AA99",
    "Qdrant-native": "#332288",
    "ACORN-1": "#AA4499",
    "ACORN-gamma": "#117733",
    "BudgetQuantHNSW": "#882255",
}

MARKERS = {
    "ExactSIMD": "o",
    "UpfrontQuantExactSIMD": "s",
    "UpfrontSQ4FastScan": "D",
    "MaskSwitchedIVF": "P",
    "AdaptiveFilteredRouter": "*",
    "FAISS-Flat-IDSelector": "X",
    "FAISS-IVF-IDSelector-nprobe32": "v",
    "FAISS-IVF-IDSelector-nprobe64": "^",
    "FAISS-HNSW-IDSelector": "<",
    "hnswlib-filter": ">",
    "usearch-overfetch-filter": "h",
    "Qdrant-native": "p",
    "ACORN-1": "8",
    "ACORN-gamma": "d",
}

SHORT = {
    "ExactSIMD": "ExactSIMD",
    "UpfrontQuantExactSIMD": "1-bit",
    "UpfrontSQ4FastScan": "SQ4",
    "MaskSwitchedIVF": "MaskIVF",
    "AdaptiveFilteredRouter": "Router",
    "FAISS-Flat-IDSelector": "FAISS-Flat",
    "FAISS-IVF-IDSelector-nprobe32": "FAISS-IVF32",
    "FAISS-IVF-IDSelector-nprobe64": "FAISS-IVF64",
    "FAISS-HNSW-IDSelector": "FAISS-HNSW",
    "hnswlib-filter": "hnswlib",
    "usearch-overfetch-filter": "usearch",
    "Qdrant-native": "Qdrant",
    "ACORN-1": "ACORN-1",
    "ACORN-gamma": r"ACORN-$\gamma$",
    "BudgetQuantHNSW": "BudgetHNSW",
}

FIG_METHODS = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
    "AdaptiveFilteredRouter",
    "FAISS-Flat-IDSelector",
    "FAISS-IVF-IDSelector-nprobe32",
    "FAISS-IVF-IDSelector-nprobe64",
    "FAISS-HNSW-IDSelector",
    "hnswlib-filter",
    "Qdrant-native",
    "ACORN-1",
    "ACORN-gamma",
    "usearch-overfetch-filter",
)

LAB_TABLE_METHODS = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
    "AdaptiveFilteredRouter",
)
EXT_TABLE_METHODS = (
    "FAISS-Flat-IDSelector",
    "FAISS-IVF-IDSelector-nprobe64",
    "FAISS-HNSW-IDSelector",
    "Qdrant-native",
    "ACORN-1",
    "ACORN-gamma",
    "hnswlib-filter",
)
REGIME_SHORT = {
    "tag_genus_tight": "D-genus",
    "and_tight_american_school": "D-and",
    "compound_range_category_medium": "D-cmp",
    "tag_band_medium": "D-band",
    "and_medium_born_american": "D-born",
    "text_len_whale": "D-whale",
    "country_DE_tight": "Y-DE",
    "and_US_SONY_tight": "Y-US/SONY",
    "year_2007_2007_camera_SONY_medium": "Y-2007",
    "and_US_Canon_medium": "Y-US/Canon",
    "camera_SONY_medium": "Y-SONY",
    "month_February_medium": "Y-Feb",
    "camera_Canon_whale": "Y-Canon",
    "year_2004_2008_whale": "Y-years",
}


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _tex_escape(text: str) -> str:
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(repl.get(ch, ch) for ch in text)


def _fmt(value: float, digits: int = 3) -> str:
    return f"{float(value):.{digits}f}"


def _fmt_recall(value: float) -> str:
    return f"{float(value):.3f}"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _cell_index(rows: list[dict[str, str]]) -> dict[tuple[str, str, str], dict[str, str]]:
    out: dict[tuple[str, str, str], dict[str, str]] = {}
    for row in rows:
        out[(row["dataset"], row["regime"], row["method"])] = row
    return out


def _regimes_for(rows: list[dict[str, str]], dataset: str) -> list[dict[str, str]]:
    seen: dict[str, dict[str, str]] = {}
    for row in rows:
        if row["dataset"] != dataset:
            continue
        seen.setdefault(
            row["regime"],
            {
                "regime": row["regime"],
                "band": row["band"],
                "selectivity": row["selectivity"],
                "filter_p50_ms": row["filter_p50_ms"],
            },
        )
    order = {"tight": 0, "medium": 1, "whale": 2}
    return sorted(seen.values(), key=lambda r: (order.get(r["band"], 9), r["regime"]))


def _recall_holding_winner(
    index: dict[tuple[str, str, str], dict[str, str]],
    dataset: str,
    regime: str,
) -> tuple[str, dict[str, str]]:
    best_name = ""
    best_row: dict[str, str] | None = None
    best_p50 = float("inf")
    methods = {method for (ds, rg, method) in index if ds == dataset and rg == regime}
    for method in methods:
        row = index[(dataset, regime, method)]
        if float(row["min_recall"]) + 1e-12 < RECALL_FLOOR:
            continue
        p50 = float(row["p50_ms"])
        if p50 < best_p50:
            best_p50 = p50
            best_name = method
            best_row = row
    if best_row is None:
        raise RuntimeError(f"no recall-holding method for {dataset}/{regime}")
    return best_name, best_row


def load_archives() -> dict[str, Any]:
    v14_raw = _load_json(V14_DIR / "raw_results.json")
    v14_csv = _load_csv(V14_DIR / "summary.csv")
    return {
        "v14_raw": v14_raw,
        "v14_csv": v14_csv,
        "v14_index": _cell_index(v14_csv),
        "v14_retune": _load_json(V14_DIR / "faiss_retune.json"),
        "v14_hw": _load_json(V14_DIR / "hardware.json"),
        "v14_manifests": _load_json(V14_DIR / "dataset_manifests.json"),
        "v12": _load_json(V12_DIR / "results.json"),
        "v12_meta": _load_json(V12_DIR / "metadata.json"),
        "v12_winners": _load_json(V12_DIR / "winner_table.json"),
        "v13_meta": _load_json(V13_DIR / "metadata.json"),
        "v13_768": _load_csv(V13_DIR / "n100000_d768" / "results.csv"),
        "v13_1536": _load_csv(V13_DIR / "n100000_d1536" / "results.csv"),
    }


def _v13_unique(rows: list[dict[str, str]], method: str) -> list[dict[str, str]]:
    cells: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows:
        if row["method"] == method:
            cells[(row["scenario"], row["variant"])] = row
    return list(cells.values())


def compute_stats(data: dict[str, Any]) -> dict[str, Any]:
    index = data["v14_index"]
    csv_rows = data["v14_csv"]
    stats: dict[str, Any] = {}

    for dataset, key in ((DBPEDIA, "dbpedia"), (YFCC, "yfcc")):
        regimes = _regimes_for(csv_rows, dataset)
        wins: dict[str, int] = defaultdict(int)
        winners = []
        for regime in regimes:
            name, row = _recall_holding_winner(index, dataset, regime["regime"])
            wins[name] += 1
            winners.append(
                {
                    "regime": regime["regime"],
                    "band": regime["band"],
                    "winner": name,
                    "p50_ms": float(row["p50_ms"]),
                    "min_recall": float(row["min_recall"]),
                }
            )
        router_min = min(
            float(index[(dataset, r["regime"], "AdaptiveFilteredRouter")]["min_recall"])
            for r in regimes
        )
        stats[f"{key}_n_regimes"] = len(regimes)
        stats[f"{key}_wins"] = dict(wins)
        stats[f"{key}_winners"] = winners
        stats[f"{key}_router_min"] = router_min
        stats[f"{key}_exact_min"] = min(
            float(index[(dataset, r["regime"], "ExactSIMD")]["min_recall"]) for r in regimes
        )

    whale = index[(DBPEDIA, "text_len_whale", "UpfrontQuantExactSIMD")]
    stats["dbpedia_whale_1bit_p50"] = float(whale["p50_ms"])
    stats["dbpedia_whale_1bit_minr"] = float(whale["min_recall"])
    stats["dbpedia_whale_exact_p50"] = float(index[(DBPEDIA, "text_len_whale", "ExactSIMD")]["p50_ms"])
    stats["dbpedia_whale_flat_p50"] = float(
        index[(DBPEDIA, "text_len_whale", "FAISS-Flat-IDSelector")]["p50_ms"]
    )
    stats["yfcc_de_exact_p50"] = float(index[(YFCC, "country_DE_tight", "ExactSIMD")]["p50_ms"])
    stats["yfcc_sony_1bit_minr"] = float(
        index[(YFCC, "camera_SONY_medium", "UpfrontQuantExactSIMD")]["min_recall"]
    )
    stats["yfcc_canon_1bit_minr"] = float(
        index[(YFCC, "camera_Canon_whale", "UpfrontQuantExactSIMD")]["min_recall"]
    )
    stats["yfcc_year_ivf32_p50"] = float(
        index[(YFCC, "year_2004_2008_whale", "FAISS-IVF-IDSelector-nprobe32")]["p50_ms"]
    )
    stats["yfcc_year_ivf32_minr"] = float(
        index[(YFCC, "year_2004_2008_whale", "FAISS-IVF-IDSelector-nprobe32")]["min_recall"]
    )
    stats["yfcc_year_exact_p50"] = float(index[(YFCC, "year_2004_2008_whale", "ExactSIMD")]["p50_ms"])
    stats["yfcc_tight_ivf64_minr"] = float(
        index[(YFCC, "country_DE_tight", "FAISS-IVF-IDSelector-nprobe64")]["min_recall"]
    )

    db_abl = data["v14_raw"]["datasets"][DBPEDIA]["rabitq_rotation_ablation"]
    yf_abl = data["v14_raw"]["datasets"][YFCC]["rabitq_rotation_ablation"]
    stats["dbpedia_plain_r98"] = db_abl["plain_min_rerank_r98"]
    stats["dbpedia_rot_r98"] = db_abl["rotated_min_rerank_r98"]
    stats["yfcc_plain_r98"] = yf_abl["plain_min_rerank_r98"]
    stats["yfcc_rot_r98"] = yf_abl["rotated_min_rerank_r98"]
    yf_plain_4000 = next(r for r in yf_abl["sweep"] if r["rerank_k"] == 4000)
    stats["yfcc_plain_r4000_min"] = float(yf_plain_4000["plain_min_recall"])
    stats["yfcc_rot_r4000_min"] = float(yf_plain_4000["rotated_min_recall"])

    v12 = data["v12"]
    stats["v12_router_min"] = min(float(row["router_min_recall"]) for row in data["v12_winners"])
    stats["v12_n_cells"] = len(data["v12_winners"])
    stats["v12_wall"] = float(v12["meta"]["wall_seconds"])
    stats["v14_wall"] = float(data["v14_raw"]["meta"]["wall_seconds"])
    stats["v14_q"] = int(data["v14_raw"]["meta"]["n_queries"])
    stats["v14_k"] = int(data["v14_raw"]["meta"]["k"])

    v13_768 = _v13_unique(data["v13_768"], "BloodAdaptive")
    v13_1536 = _v13_unique(data["v13_1536"], "BloodAdaptive")
    stats["v13_768_adaptive_min"] = min(float(r["min_recall"]) for r in v13_768)
    stats["v13_1536_adaptive_min"] = min(float(r["min_recall"]) for r in v13_1536)
    stats["v13_768_adaptive_p50"] = sum(float(r["p50_ms"]) for r in v13_768) / len(v13_768)
    stats["v13_1536_adaptive_p50"] = sum(float(r["p50_ms"]) for r in v13_1536) / len(v13_1536)
    stats["v13_768_n"] = len(v13_768)
    stats["v13_1536_n"] = len(v13_1536)

    public_regimes = stats["dbpedia_n_regimes"] + stats["yfcc_n_regimes"]
    stats["public_n_regimes"] = public_regimes
    stats["public_router_min"] = min(stats["dbpedia_router_min"], stats["yfcc_router_min"])
    return stats


def write_numbers(stats: dict[str, Any], data: dict[str, Any], out_dir: Path) -> Path:
    v12 = data["v12"]
    hw = data["v14_hw"]
    versions = hw["versions"]
    lines = [
        "% Auto-generated by scripts/generate_paper_assets.py. Do not edit.",
        rf"\newcommand{{\VfourteenWall}}{{{_fmt(stats['v14_wall'], 2)}}}",
        rf"\newcommand{{\VtwelveWall}}{{{_fmt(stats['v12_wall'], 2)}}}",
        rf"\newcommand{{\VfourteenQ}}{{{stats['v14_q']}}}",
        rf"\newcommand{{\VfourteenK}}{{{stats['v14_k']}}}",
        rf"\newcommand{{\DbpediaNRegimes}}{{{stats['dbpedia_n_regimes']}}}",
        rf"\newcommand{{\YfccNRegimes}}{{{stats['yfcc_n_regimes']}}}",
        rf"\newcommand{{\PublicNRegimes}}{{{stats['public_n_regimes']}}}",
        rf"\newcommand{{\DbpediaExactWins}}{{{stats['dbpedia_wins'].get('ExactSIMD', 0)}}}",
        rf"\newcommand{{\DbpediaOneBitWins}}{{{stats['dbpedia_wins'].get('UpfrontQuantExactSIMD', 0)}}}",
        rf"\newcommand{{\YfccExactWins}}{{{stats['yfcc_wins'].get('ExactSIMD', 0)}}}",
        rf"\newcommand{{\YfccIvfWins}}{{{stats['yfcc_wins'].get('FAISS-IVF-IDSelector-nprobe32', 0) + stats['yfcc_wins'].get('FAISS-IVF-IDSelector-nprobe64', 0)}}}",
        rf"\newcommand{{\YfccIvfThirtyTwoWins}}{{{stats['yfcc_wins'].get('FAISS-IVF-IDSelector-nprobe32', 0)}}}",
        rf"\newcommand{{\YfccIvfSixtyFourWins}}{{{stats['yfcc_wins'].get('FAISS-IVF-IDSelector-nprobe64', 0)}}}",
        rf"\newcommand{{\DbpediaWhaleOneBitPfifty}}{{{_fmt(stats['dbpedia_whale_1bit_p50'])}}}",
        rf"\newcommand{{\DbpediaWhaleExactPfifty}}{{{_fmt(stats['dbpedia_whale_exact_p50'])}}}",
        rf"\newcommand{{\DbpediaWhaleFlatPfifty}}{{{_fmt(stats['dbpedia_whale_flat_p50'])}}}",
        rf"\newcommand{{\YfccDeExactPfifty}}{{{_fmt(stats['yfcc_de_exact_p50'])}}}",
        rf"\newcommand{{\YfccSonyOneBitMinR}}{{{_fmt_recall(stats['yfcc_sony_1bit_minr'])}}}",
        rf"\newcommand{{\YfccCanonOneBitMinR}}{{{_fmt_recall(stats['yfcc_canon_1bit_minr'])}}}",
        rf"\newcommand{{\YfccYearIvfPfifty}}{{{_fmt(stats['yfcc_year_ivf32_p50'])}}}",
        rf"\newcommand{{\YfccYearExactPfifty}}{{{_fmt(stats['yfcc_year_exact_p50'])}}}",
        rf"\newcommand{{\YfccTightIvfMinR}}{{{_fmt_recall(stats['yfcc_tight_ivf64_minr'])}}}",
        rf"\newcommand{{\PublicRouterMinR}}{{{_fmt_recall(stats['public_router_min'])}}}",
        rf"\newcommand{{\VtwelveRouterMinR}}{{{_fmt_recall(stats['v12_router_min'])}}}",
        rf"\newcommand{{\VtwelveNCells}}{{{stats['v12_n_cells']}}}",
        rf"\newcommand{{\DbpediaPlainRninetyeight}}{{{stats['dbpedia_plain_r98']}}}",
        rf"\newcommand{{\DbpediaRotRninetyeight}}{{{stats['dbpedia_rot_r98']}}}",
        rf"\newcommand{{\YfccRotRninetyeight}}{{{stats['yfcc_rot_r98']}}}",
        rf"\newcommand{{\YfccPlainRfourkMinR}}{{{_fmt_recall(stats['yfcc_plain_r4000_min'])}}}",
        rf"\newcommand{{\YfccRotRfourkMinR}}{{{_fmt_recall(stats['yfcc_rot_r4000_min'])}}}",
        rf"\newcommand{{\FaissVersion}}{{{_tex_escape(str(versions['faiss']))}}}",
        rf"\newcommand{{\UsearchVersion}}{{{_tex_escape(str(versions['usearch']))}}}",
        rf"\newcommand{{\QdrantVersion}}{{{_tex_escape(str(versions['qdrant_version']))}}}",
        rf"\newcommand{{\VthirteenAdaptiveMinRseven}}{{{_fmt_recall(stats['v13_768_adaptive_min'])}}}",
        rf"\newcommand{{\VthirteenAdaptiveMinRfifteen}}{{{_fmt_recall(stats['v13_1536_adaptive_min'])}}}",
        rf"\newcommand{{\VthirteenAdaptivePfiftySeven}}{{{_fmt(stats['v13_768_adaptive_p50'])}}}",
        rf"\newcommand{{\VthirteenAdaptivePfiftyFifteen}}{{{_fmt(stats['v13_1536_adaptive_p50'])}}}",
        rf"\newcommand{{\DbpediaPeakRss}}{{{_fmt(data['v14_raw']['datasets'][DBPEDIA]['peak_rss_mb'], 1)}}}",
        rf"\newcommand{{\YfccPeakRss}}{{{_fmt(data['v14_raw']['datasets'][YFCC]['peak_rss_mb'], 1)}}}",
    ]

    scale_macro = {
        "n100000_d768": "SevenSixEight",
        "n100000_d1536": "FifteenThirtySix",
        "n200000_d768": "TwoHundredK",
    }
    method_macro = {
        "ExactSIMD": "Exact",
        "UpfrontQuantExactSIMD": "OneBit",
        "BudgetQuantHNSW": "Budget",
        "AdaptiveFilteredRouter": "Router",
    }
    for scale, stag in scale_macro.items():
        block = v12["scales"][scale]["aggregate"]["0.98"]
        for method, mtag in method_macro.items():
            cell = block[method]
            lines.append(
                rf"\newcommand{{\Vtwelve{stag}{mtag}Pfifty}}{{{_fmt(cell['mean_p50_ms'])}}}"
            )
            lines.append(
                rf"\newcommand{{\Vtwelve{stag}{mtag}MinR}}{{{_fmt_recall(cell['min_recall'])}}}"
            )
        filt = block["ExactSIMD"]["mean_filter_p50_ms"]
        lines.append(rf"\newcommand{{\Vtwelve{stag}FilterPfifty}}{{{_fmt(filt)}}}")

    path = out_dir / "numbers.tex"
    _write(path, "\n".join(lines) + "\n")
    return path


def _headline_table(
    data: dict[str, Any],
    dataset: str,
    methods: tuple[str, ...],
    caption_label: str,
    caption: str,
) -> str:
    index = data["v14_index"]
    regimes = _regimes_for(data["v14_csv"], dataset)
    cols = "llr" + "r" * (2 * len(methods))
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\scriptsize",
        rf"\caption{{{caption}}}",
        rf"\label{{{caption_label}}}",
        r"\setlength{\tabcolsep}{2.6pt}",
        rf"\begin{{tabular}}{{{cols}}}",
        r"\toprule",
    ]
    head = ["ID", "Band", "sel."]
    for method in methods:
        head.append(rf"\multicolumn{{2}}{{c}}{{{SHORT[method]}}}")
    lines.append(" & ".join(head) + r" \\")
    sub = ["", "", ""]
    for _ in methods:
        sub.extend(["p50", "minR"])
    lines.append(" & ".join(sub) + r" \\")
    lines.append(r"\midrule")
    for regime in regimes:
        cells = [
            REGIME_SHORT[regime["regime"]],
            regime["band"],
            _fmt(float(regime["selectivity"]), 4),
        ]
        winner, _ = _recall_holding_winner(index, dataset, regime["regime"])
        for method in methods:
            row = index[(dataset, regime["regime"], method)]
            p50 = _fmt(float(row["p50_ms"]))
            minr = _fmt_recall(float(row["min_recall"]))
            if method == winner:
                p50 = rf"\textbf{{{p50}}}"
            if float(row["min_recall"]) + 1e-12 < RECALL_FLOOR:
                minr = rf"\textit{{{minr}}}"
            cells.extend([p50, minr])
        lines.append(" & ".join(cells) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""])
    return "\n".join(lines)


def write_tables(data: dict[str, Any], stats: dict[str, Any], out_dir: Path) -> list[Path]:
    written: list[Path] = []
    index = data["v14_index"]

    dbpedia = "\n".join(
        [
            _headline_table(
                data,
                DBPEDIA,
                LAB_TABLE_METHODS,
                "tab:dbpedia",
                r"DBpedia $100\mathrm{K}\times 1536$ compiled lab methods. "
                r"IDs: D-genus $=$ \texttt{tag\_genus\_tight}, D-and $=$ \texttt{and\_tight\_american\_school}, "
                r"D-cmp $=$ \texttt{compound\_range\_category\_medium}, D-band $=$ \texttt{tag\_band\_medium}, "
                r"D-born $=$ \texttt{and\_medium\_born\_american}, D-whale $=$ \texttt{text\_len\_whale}. "
                r"p50 is ANN latency in milliseconds; minR is min Recall@10 over $Q=16$ queries. "
                r"Bold p50 marks the recall-holding winner among \emph{all} methods "
                r"(min Recall@10 $\ge 0.98$). Italic minR marks a miss of that floor.",
            ),
            _headline_table(
                data,
                DBPEDIA,
                EXT_TABLE_METHODS,
                "tab:dbpedia-ext",
                r"DBpedia external engines on the same queries as Table~\ref{tab:dbpedia}. "
                r"Qdrant p50 includes localhost HTTP and payload filters. "
                r"hnswlib uses the Python filter callback. Italic minR misses the $0.98$ floor.",
            ),
        ]
    )
    path = out_dir / "tab_dbpedia.tex"
    _write(path, dbpedia)
    written.append(path)

    yfcc = "\n".join(
        [
            _headline_table(
                data,
                YFCC,
                LAB_TABLE_METHODS,
                "tab:yfcc",
                r"YFCC $100\mathrm{K}\times 192$ compiled lab methods. "
                r"IDs: Y-DE $=$ \texttt{country\_DE\_tight}, Y-US/SONY $=$ \texttt{and\_US\_SONY\_tight}, "
                r"Y-2007 $=$ \texttt{year\_2007\_2007\_camera\_SONY\_medium}, "
                r"Y-US/Canon $=$ \texttt{and\_US\_Canon\_medium}, Y-SONY $=$ \texttt{camera\_SONY\_medium}, "
                r"Y-Feb $=$ \texttt{month\_February\_medium}, Y-Canon $=$ \texttt{camera\_Canon\_whale}, "
                r"Y-years $=$ \texttt{year\_2004\_2008\_whale}. "
                r"Unrotated 1-bit min Recall@10 collapses on medium and whale cells.",
            ),
            _headline_table(
                data,
                YFCC,
                EXT_TABLE_METHODS,
                "tab:yfcc-ext",
                r"YFCC external engines on the same queries as Table~\ref{tab:yfcc}. "
                r"FAISS-IVF wins three recall-holding regimes at this low dimension. "
                r"Tight-filter IVF min recall falls to $0.500$ on Y-DE.",
            ),
        ]
    )
    path = out_dir / "tab_yfcc.tex"
    _write(path, yfcc)
    written.append(path)

    # Rotation ablation.
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\scriptsize",
        r"\caption{RaBitQ-style orthogonal rotation before 1-bit signs. "
        r"Each cell is mean/min Recall@10 over the public query set.}",
        r"\label{tab:rotation}",
        r"\begin{tabular}{lcccc}",
        r"\toprule",
        r"$R$ & \multicolumn{2}{c}{DBpedia $D=1536$} & \multicolumn{2}{c}{YFCC $D=192$} \\",
        r" & plain & rotated & plain & rotated \\",
        r"\midrule",
    ]
    db_sweep = {
        row["rerank_k"]: row
        for row in data["v14_raw"]["datasets"][DBPEDIA]["rabitq_rotation_ablation"]["sweep"]
    }
    yf_sweep = {
        row["rerank_k"]: row
        for row in data["v14_raw"]["datasets"][YFCC]["rabitq_rotation_ablation"]["sweep"]
    }
    for rerank in (40, 100, 400, 1000, 4000):
        drow = db_sweep[rerank]
        yrow = yf_sweep[rerank]
        lines.append(
            " & ".join(
                [
                    str(rerank),
                    f"{_fmt_recall(drow['plain_mean_recall'])}/{_fmt_recall(drow['plain_min_recall'])}",
                    f"{_fmt_recall(drow['rotated_mean_recall'])}/{_fmt_recall(drow['rotated_min_recall'])}",
                    f"{_fmt_recall(yrow['plain_mean_recall'])}/{_fmt_recall(yrow['plain_min_recall'])}",
                    f"{_fmt_recall(yrow['rotated_mean_recall'])}/{_fmt_recall(yrow['rotated_min_recall'])}",
                ]
            )
            + r" \\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
    path = out_dir / "tab_rotation.tex"
    _write(path, "\n".join(lines))
    written.append(path)

    # v12 aggregate.
    v12 = data["v12"]
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\scriptsize",
        r"\caption{v12 production-scenario aggregates at recall tier $R\ge 0.98$. "
        r"p50 is the mean of per-cell ANN p50 values.}",
        r"\label{tab:vtwelve}",
        r"\begin{tabular}{llrr}",
        r"\toprule",
        r"Scale & Method & p50 ms & min R \\",
        r"\midrule",
    ]
    methods = [
        "ExactSIMD",
        "UpfrontQuantExactSIMD",
        "BudgetQuantHNSW",
        "AdaptiveFilteredRouter",
    ]
    scale_names = {
        "n100000_d768": r"$100$K/$768$",
        "n100000_d1536": r"$100$K/$1536$",
        "n200000_d768": r"$200$K/$768$",
    }
    for scale, label in scale_names.items():
        block = v12["scales"][scale]["aggregate"]["0.98"]
        first = True
        for method in methods:
            cell = block[method]
            scale_cell = label if first else ""
            first = False
            minr = _fmt_recall(cell["min_recall"])
            if float(cell["min_recall"]) + 1e-12 < RECALL_FLOOR:
                minr = rf"\textit{{{minr}}}"
            lines.append(
                f"{scale_cell} & {SHORT[method]} & {_fmt(cell['mean_p50_ms'])} & {minr} \\\\"
            )
        lines.append(r"\midrule")
    lines[-1] = r"\bottomrule"
    lines.extend([r"\end{tabular}", r"\end{table}", ""])
    path = out_dir / "tab_v12.tex"
    _write(path, "\n".join(lines))
    written.append(path)

    # FAISS retune.
    retune = data["v14_retune"]
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\scriptsize",
        r"\caption{FAISS retune on DBpedia: \texttt{efSearch}$=512$ and \texttt{nprobe}$=128$. "
        r"Tight and medium min Recall@10 remain below $0.98$.}",
        r"\label{tab:retune}",
        r"\begin{tabular}{lrrrr}",
        r"\toprule",
        r"ID & \multicolumn{2}{c}{HNSW ef=512} & \multicolumn{2}{c}{IVF nprobe=128} \\",
        r" & p50 & minR & p50 & minR \\",
        r"\midrule",
    ]
    db_retune = retune[DBPEDIA]
    for regime in _regimes_for(data["v14_csv"], DBPEDIA):
        name = regime["regime"]
        h = db_retune["hnsw_ef512"][name]
        iv = db_retune["ivf_nprobe128"][name]
        lines.append(
            " & ".join(
                [
                    REGIME_SHORT[name],
                    _fmt(h["p50_ms"]),
                    _fmt_recall(h["min_recall"]),
                    _fmt(iv["p50_ms"]),
                    _fmt_recall(iv["min_recall"]),
                ]
            )
            + r" \\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
    path = out_dir / "tab_faiss_retune.tex"
    _write(path, "\n".join(lines))
    written.append(path)

    # Builds.
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\scriptsize",
        r"\caption{Index build wall time in seconds on the v14 host.}",
        r"\label{tab:builds}",
        r"\begin{tabular}{lrr}",
        r"\toprule",
        r"Index & DBpedia & YFCC \\",
        r"\midrule",
    ]
    build_keys = [
        ("lab_sidecar_s", "Lab 1-bit sidecar"),
        ("lab_ivf_s", "Lab IVF"),
        ("FAISS-Flat-IDSelector", "FAISS-Flat"),
        ("FAISS-IVF-IDSelector-nprobe32", "FAISS-IVF"),
        ("FAISS-HNSW-IDSelector", "FAISS-HNSW"),
        ("hnswlib-filter", "hnswlib"),
        ("usearch-overfetch-filter", "usearch"),
        ("Qdrant-native", "Qdrant native"),
        ("ACORN-1", "ACORN-1"),
        ("ACORN-gamma", r"ACORN-$\gamma$"),
    ]
    db_builds = data["v14_raw"]["datasets"][DBPEDIA]["builds"]
    yf_builds = data["v14_raw"]["datasets"][YFCC]["builds"]
    for key, label in build_keys:
        lines.append(
            f"{label} & {_fmt(db_builds[key], 2)} & {_fmt(yf_builds[key], 2)} \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
    path = out_dir / "tab_builds.tex"
    _write(path, "\n".join(lines))
    written.append(path)

    # v13 Blood prototype.
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\scriptsize",
        r"\caption{v13 native Blood VectorDB prototype on the v12 scenarios. "
        r"p50 is the mean of 16 scenario-variant cells.}",
        r"\label{tab:blood}",
        r"\begin{tabular}{llrr}",
        r"\toprule",
        r"Scale & Method & p50 ms & min R \\",
        r"\midrule",
    ]
    for scale, rows, label in (
        ("n100000_d768", data["v13_768"], r"$100$K/$768$"),
        ("n100000_d1536", data["v13_1536"], r"$100$K/$1536$"),
    ):
        first = True
        for method in ("BloodExact", "BloodQuant1Bit", "BloodAdaptive"):
            cells = _v13_unique(rows, method)
            p50 = sum(float(r["p50_ms"]) for r in cells) / len(cells)
            minr = min(float(r["min_recall"]) for r in cells)
            scale_cell = label if first else ""
            first = False
            lines.append(
                f"{scale_cell} & {_tex_escape(method)} & {_fmt(p50)} & {_fmt_recall(minr)} \\\\"
            )
        lines.append(r"\midrule")
    lines[-1] = r"\bottomrule"
    lines.extend([r"\end{tabular}", r"\end{table}", ""])
    path = out_dir / "tab_v13.tex"
    _write(path, "\n".join(lines))
    written.append(path)

    # Appendix full tables, split so the type stays readable.
    appendix_groups = (
        (LAB_TABLE_METHODS + ("usearch-overfetch-filter",), "lab"),
        (EXT_TABLE_METHODS + ("FAISS-IVF-IDSelector-nprobe32",), "ext"),
    )
    for dataset, stem, label_prefix in (
        (DBPEDIA, "tab_appendix_dbpedia.tex", "tab:app-dbpedia"),
        (YFCC, "tab_appendix_yfcc.tex", "tab:app-yfcc"),
    ):
        chunks: list[str] = []
        for methods, suffix in appendix_groups:
            lines = [
                r"\begin{table*}[t]",
                r"\centering",
                r"\small",
                rf"\caption{{v14 archive extract for {_tex_escape(dataset)} ({suffix} methods). "
                r"Each cell is min Recall@10 / p50 ms.}",
                rf"\label{{{label_prefix}-{suffix}}}",
                r"\setlength{\tabcolsep}{2.4pt}",
                r"\begin{tabular}{l" + "r" * len(methods) + "}",
                r"\toprule",
                "ID & " + " & ".join(SHORT[m] for m in methods) + r" \\",
                r"\midrule",
            ]
            for regime in _regimes_for(data["v14_csv"], dataset):
                cells = [REGIME_SHORT[regime["regime"]]]
                for method in methods:
                    row = index[(dataset, regime["regime"], method)]
                    cells.append(
                        f"{_fmt_recall(float(row['min_recall']))}/{_fmt(float(row['p50_ms']))}"
                    )
                lines.append(" & ".join(cells) + r" \\")
            lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""])
            chunks.append("\n".join(lines))
        path = out_dir / stem
        _write(path, "\n".join(chunks))
        written.append(path)

    winners_path = out_dir / "winners.json"
    payload = {
        "dbpedia_wins": stats["dbpedia_wins"],
        "yfcc_wins": stats["yfcc_wins"],
        "dbpedia_winners": stats["dbpedia_winners"],
        "yfcc_winners": stats["yfcc_winners"],
        "public_router_min": stats["public_router_min"],
        "v12_router_min": stats["v12_router_min"],
    }
    _write(winners_path, json.dumps(payload, indent=2) + "\n")
    written.append(winners_path)
    return written


def _style_axes(ax: Any) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, which="both", axis="both", linestyle=":", linewidth=0.4, alpha=0.7)
    ax.axhline(RECALL_FLOOR, color="#666666", linestyle="--", linewidth=0.7, zorder=0)
    ax.set_ylim(-0.04, 1.08)
    ax.set_ylabel("min Recall@10")


def plot_pareto(
    data: dict[str, Any],
    dataset: str,
    title: str,
    out_dir: Path,
    stem: str,
) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    index = data["v14_index"]
    regimes = _regimes_for(data["v14_csv"], dataset)
    bands = [("tight", "Tight"), ("medium", "Medium"), ("whale", "Whale")]
    fig, axes = plt.subplots(1, 3, figsize=(7.15, 3.15), sharey=True)
    handles = []
    labels = []
    for ax, (band, band_title) in zip(axes, bands, strict=True):
        band_regimes = [r for r in regimes if r["band"] == band]
        _style_axes(ax)
        if band == "whale":
            ax.set_xscale("linear")
            ax.xaxis.set_major_locator(plt.MaxNLocator(nbins=5))
        else:
            ax.set_xscale("log")
        ax.set_xlabel("p50 latency (ms)")
        n_band = len(band_regimes)
        suffix = "s" if n_band != 1 else ""
        ax.set_title(f"{band_title} ({n_band} regime{suffix})", fontsize=8)
        for method in FIG_METHODS:
            xs = []
            ys = []
            for regime in band_regimes:
                row = index[(dataset, regime["regime"], method)]
                xs.append(float(row["p50_ms"]))
                ys.append(float(row["min_recall"]))
            if not xs:
                continue
            sc = ax.scatter(
                xs,
                ys,
                s=28 if method != "AdaptiveFilteredRouter" else 46,
                c=OKABE[method],
                marker=MARKERS[method],
                edgecolors="black" if method.startswith("FAISS-HNSW") else "none",
                linewidths=0.3,
                alpha=0.92,
                zorder=3,
                label=SHORT[method].replace(r"ACORN-$\gamma$", "ACORN-γ"),
            )
            label = sc.get_label()
            if label not in labels:
                handles.append(sc)
                labels.append(label)
        ax.tick_params(labelsize=7)
    axes[0].set_ylabel("min Recall@10")
    fig.suptitle(title, fontsize=9, y=1.02)
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=7,
        frameon=False,
        fontsize=6.2,
        bbox_to_anchor=(0.5, -0.16),
        handletextpad=0.3,
        columnspacing=0.8,
    )
    fig.tight_layout()
    return _save_fig(fig, out_dir, stem)


def plot_rotation(data: dict[str, Any], out_dir: Path) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(7.15, 2.85), sharey=True)
    specs = (
        (DBPEDIA, r"DBpedia $D=1536$", axes[0]),
        (YFCC, r"YFCC $D=192$", axes[1]),
    )
    for dataset, title, ax in specs:
        sweep = data["v14_raw"]["datasets"][dataset]["rabitq_rotation_ablation"]["sweep"]
        xs = [row["rerank_k"] for row in sweep]
        ax.plot(
            xs,
            [row["plain_min_recall"] for row in sweep],
            color="#0072B2",
            marker="o",
            linewidth=1.3,
            label="plain min",
        )
        ax.plot(
            xs,
            [row["plain_mean_recall"] for row in sweep],
            color="#0072B2",
            marker="o",
            linewidth=1.0,
            linestyle="--",
            label="plain mean",
        )
        ax.plot(
            xs,
            [row["rotated_min_recall"] for row in sweep],
            color="#D55E00",
            marker="s",
            linewidth=1.3,
            label="rotated min",
        )
        ax.plot(
            xs,
            [row["rotated_mean_recall"] for row in sweep],
            color="#D55E00",
            marker="s",
            linewidth=1.0,
            linestyle="--",
            label="rotated mean",
        )
        ax.axhline(RECALL_FLOOR, color="#666666", linestyle=":", linewidth=0.7)
        ax.set_xscale("log")
        ax.set_xticks(xs)
        ax.set_xticklabels([str(x) for x in xs])
        ax.set_xlabel("rerank budget $R$")
        ax.set_title(title, fontsize=8)
        ax.set_ylim(-0.04, 1.08)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(True, linestyle=":", linewidth=0.4, alpha=0.7)
        ax.tick_params(labelsize=7)
    axes[0].set_ylabel("Recall@10")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=6.5,
        bbox_to_anchor=(0.5, -0.08),
    )
    fig.tight_layout()
    return _save_fig(fig, out_dir, "fig3_rotation_ablation")


def plot_router(data: dict[str, Any], out_dir: Path) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    fig, axes = plt.subplots(1, 2, figsize=(7.15, 3.05))

    # Left: v12 aggregate p50 at R>=0.98.
    ax = axes[0]
    scales = ["n100000_d768", "n100000_d1536", "n200000_d768"]
    scale_labels = ["100K/768", "100K/1536", "200K/768"]
    methods = [
        "ExactSIMD",
        "UpfrontQuantExactSIMD",
        "BudgetQuantHNSW",
        "AdaptiveFilteredRouter",
    ]
    x = np.arange(len(scales))
    width = 0.18
    for i, method in enumerate(methods):
        ys = [
            float(data["v12"]["scales"][scale]["aggregate"]["0.98"][method]["mean_p50_ms"])
            for scale in scales
        ]
        ax.bar(
            x + (i - 1.5) * width,
            ys,
            width=width,
            color=OKABE[method],
            label=SHORT[method],
            edgecolor="none",
        )
    ax.set_xticks(x)
    ax.set_xticklabels(scale_labels, fontsize=7)
    ax.set_ylabel("aggregate ANN p50 (ms)")
    ax.set_title(r"v12 production scenarios, $R\geq 0.98$", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=6.2, ncol=2)
    ax.tick_params(labelsize=7)
    ax.grid(True, axis="y", linestyle=":", linewidth=0.4, alpha=0.7)

    # Right: v14 router vs ExactSIMD p50, min recall annotated by marker fill.
    ax = axes[1]
    index = data["v14_index"]
    labels = []
    exact_p50 = []
    router_p50 = []
    short_regime = {
        "tag_genus_tight": "D-genus",
        "and_tight_american_school": "D-and",
        "compound_range_category_medium": "D-cmp",
        "tag_band_medium": "D-band",
        "and_medium_born_american": "D-born",
        "text_len_whale": "D-whale",
        "country_DE_tight": "Y-DE",
        "and_US_SONY_tight": "Y-US/SONY",
        "year_2007_2007_camera_SONY_medium": "Y-2007",
        "and_US_Canon_medium": "Y-US/Canon",
        "camera_SONY_medium": "Y-SONY",
        "month_February_medium": "Y-Feb",
        "camera_Canon_whale": "Y-Canon",
        "year_2004_2008_whale": "Y-years",
    }
    for dataset in (DBPEDIA, YFCC):
        for regime in _regimes_for(data["v14_csv"], dataset):
            labels.append(short_regime[regime["regime"]])
            exact_p50.append(float(index[(dataset, regime["regime"], "ExactSIMD")]["p50_ms"]))
            router_p50.append(
                float(index[(dataset, regime["regime"], "AdaptiveFilteredRouter")]["p50_ms"])
            )
    xpos = np.arange(len(labels))
    ax.plot(xpos, exact_p50, color=OKABE["ExactSIMD"], marker="o", linewidth=1.1, label="ExactSIMD")
    ax.plot(
        xpos,
        router_p50,
        color=OKABE["AdaptiveFilteredRouter"],
        marker="*",
        linewidth=1.1,
        label="Router",
    )
    ax.set_xticks(xpos)
    ax.set_xticklabels(labels, fontsize=5.5, rotation=55, ha="right")
    ax.set_ylabel("p50 latency (ms)")
    ax.set_title(r"v14 public regimes (all router minR $=1$)", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=6.5)
    ax.tick_params(labelsize=7)
    ax.grid(True, axis="y", linestyle=":", linewidth=0.4, alpha=0.7)
    fig.tight_layout()
    return _save_fig(fig, out_dir, "fig4_router_stability")


def _save_fig(fig: Any, out_dir: Path, stem: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for ext in ("pdf", "png"):
        path = out_dir / f"{stem}.{ext}"
        fig.savefig(path, dpi=300, bbox_inches="tight")
        written.append(path)
    import matplotlib.pyplot as plt

    plt.close(fig)
    return written


def generate(
    paper_dir: Path,
    *,
    figures: bool = True,
) -> dict[str, Any]:
    data = load_archives()
    stats = compute_stats(data)
    tables_dir = paper_dir / "tables"
    figures_dir = paper_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    write_numbers(stats, data, tables_dir)
    write_tables(data, stats, tables_dir)
    figure_paths: list[Path] = []
    if figures:
        figure_paths.extend(
            plot_pareto(
                data,
                DBPEDIA,
                r"DBpedia 100K $\times$ 1536: min Recall@10 vs p50",
                figures_dir,
                "fig1_dbpedia_pareto",
            )
        )
        figure_paths.extend(
            plot_pareto(
                data,
                YFCC,
                r"YFCC 100K $\times$ 192: min Recall@10 vs p50",
                figures_dir,
                "fig2_yfcc_pareto",
            )
        )
        figure_paths.extend(plot_rotation(data, figures_dir))
        figure_paths.extend(plot_router(data, figures_dir))
    _assert_headlines(stats)
    return {"stats": stats, "figures": [str(p) for p in figure_paths]}


def _assert_headlines(stats: dict[str, Any]) -> None:
    if stats["dbpedia_wins"].get("ExactSIMD") != 5:
        raise RuntimeError(f"expected ExactSIMD 5 DBpedia wins, got {stats['dbpedia_wins']}")
    if stats["dbpedia_wins"].get("UpfrontQuantExactSIMD") != 1:
        raise RuntimeError(f"expected 1-bit DBpedia whale win, got {stats['dbpedia_wins']}")
    if stats["yfcc_wins"].get("ExactSIMD") != 5:
        raise RuntimeError(f"expected ExactSIMD 5 YFCC wins, got {stats['yfcc_wins']}")
    ivf_wins = stats["yfcc_wins"].get("FAISS-IVF-IDSelector-nprobe32", 0) + stats[
        "yfcc_wins"
    ].get("FAISS-IVF-IDSelector-nprobe64", 0)
    if ivf_wins != 3:
        raise RuntimeError(f"expected FAISS-IVF 3 YFCC wins, got {stats['yfcc_wins']}")
    if abs(stats["public_router_min"] - 1.0) > 1e-12:
        raise RuntimeError("router min recall is not 1.000 on every public regime")
    if stats["public_n_regimes"] != 14:
        raise RuntimeError(f"expected 14 public regimes, got {stats['public_n_regimes']}")
    if abs(stats["v12_router_min"] - 1.0) > 1e-12:
        raise RuntimeError("v12 router min recall is not 1.000")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper-dir", type=Path, default=DEFAULT_PAPER)
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args(argv)
    generate(args.paper_dir, figures=not args.tables_only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
