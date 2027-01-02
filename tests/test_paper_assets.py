"""Paper asset generation stays offline and archive-backed."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "generate_paper_assets.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("generate_paper_assets", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generate_paper_tables_from_immutable_archives(tmp_path):
    module = _load_module()
    result = module.generate(tmp_path, figures=False)
    stats = result["stats"]
    assert stats["dbpedia_wins"]["ExactSIMD"] == 5
    assert stats["dbpedia_wins"]["UpfrontQuantExactSIMD"] == 1
    assert stats["yfcc_wins"]["ExactSIMD"] == 5
    assert stats["public_n_regimes"] == 14
    assert stats["public_router_min"] == 1.0
    numbers = (tmp_path / "tables" / "numbers.tex").read_text(encoding="utf-8")
    assert r"\newcommand{\DbpediaWhaleOneBitPfifty}{3.418}" in numbers
    assert r"\newcommand{\DbpediaWhaleExactPfifty}{10.775}" in numbers
    assert r"\newcommand{\DbpediaWhaleFlatPfifty}{21.467}" in numbers
    dbpedia = (tmp_path / "tables" / "tab_dbpedia.tex").read_text(encoding="utf-8")
    assert "D-whale" in dbpedia
    assert "3.418" in dbpedia
