#!/usr/bin/env python3
"""Download the v14 public filtered-ANN datasets and write SHA-256 manifests.

Raw files land under data/v14_public/ (gitignored). Unit tests never call this
script and never download these files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "data" / "v14_public"
USER_AGENT = "filtered-ann-lab/0.14 (research; +https://github.com/ahmadshah2103/filtered-ann-lab)"

DATASETS: tuple[dict[str, Any], ...] = (
    {
        "name": "dbpedia-openai3-large-1536-100k",
        "role": "dataset_a_llm_embeddings",
        "license": (
            "HuggingFace card for Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K "
            "does not declare a license field. Underlying DBpedia abstracts are CC-BY-SA 3.0; "
            "OpenAI text-embedding-3-large vectors are subject to OpenAI terms of use."
        ),
        "homepage": (
            "https://huggingface.co/datasets/"
            "Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K"
        ),
        "n_source": 100_000,
        "dim": 1536,
        "files": (
            {
                "filename": "dbpedia100k/train-00000-of-00003.parquet",
                "url": (
                    "https://huggingface.co/datasets/"
                    "Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K/"
                    "resolve/main/data/train-00000-of-00003.parquet"
                ),
            },
            {
                "filename": "dbpedia100k/train-00001-of-00003.parquet",
                "url": (
                    "https://huggingface.co/datasets/"
                    "Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K/"
                    "resolve/main/data/train-00001-of-00003.parquet"
                ),
            },
            {
                "filename": "dbpedia100k/train-00002-of-00003.parquet",
                "url": (
                    "https://huggingface.co/datasets/"
                    "Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K/"
                    "resolve/main/data/train-00002-of-00003.parquet"
                ),
            },
        ),
    },
    {
        "name": "yfcc-100k-filtered",
        "role": "dataset_b_bigann_filtered",
        "license": "CC BY 4.0 (NeurIPS 2023 BigANN filtered track / YFCC100M CLIP descriptors)",
        "homepage": "https://big-ann-benchmarks.com/",
        "n_source": 1_000_000,
        "n_subset": 100_000,
        "dim": 192,
        "files": (
            {
                "filename": "yfcc100k/base.1M.u8bin",
                "url": "https://comp21storage.z5.web.core.windows.net/yfcc/base.1M.u8bin",
            },
            {
                "filename": "yfcc100k/base.1M.jsonl",
                "url": "https://comp21storage.z5.web.core.windows.net/yfcc/base.1M.jsonl",
            },
            {
                "filename": "yfcc100k/query.public.100K.u8bin",
                "url": "https://comp21storage.z5.web.core.windows.net/yfcc/query.public.100K.u8bin",
            },
            {
                "filename": "yfcc100k/query.public.100K.jsonl",
                "url": "https://comp21storage.z5.web.core.windows.net/yfcc/query.public.100K.jsonl",
            },
        ),
    },
)


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def download_file(url: str, dest: Path, timeout: int = 180) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp, tmp.open("wb") as out:
        while True:
            block = resp.read(1 << 20)
            if not block:
                break
            out.write(block)
    tmp.replace(dest)
    return dest


def fetch_all(out_dir: Path) -> dict[str, Any]:
    manifests: dict[str, Any] = {"root": str(out_dir), "datasets": []}
    for spec in DATASETS:
        files = []
        for item in spec["files"]:
            dest = out_dir / item["filename"]
            download_file(item["url"], dest)
            files.append(
                {
                    "filename": item["filename"],
                    "url": item["url"],
                    "bytes": int(dest.stat().st_size),
                    "sha256": sha256_file(dest),
                }
            )
        manifests["datasets"].append(
            {
                "name": spec["name"],
                "role": spec["role"],
                "license": spec["license"],
                "homepage": spec["homepage"],
                "n_source": spec["n_source"],
                "n_subset": spec.get("n_subset", spec["n_source"]),
                "dim": spec["dim"],
                "files": files,
            }
        )
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifests, indent=2), encoding="utf-8")
    return manifests


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    manifests = fetch_all(args.out_dir)
    print(json.dumps(manifests, indent=2))
    print(f"Wrote {args.out_dir / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
