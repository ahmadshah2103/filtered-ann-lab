"""Load v14 public filtered-ANN datasets and build real-attribute query suites."""

from __future__ import annotations

import json
import struct
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from filtered_ann_lab.workloads.real_embeddings import sha256_file

DBPEDIA_TAGS: tuple[str, ...] = (
    "born",
    "american",
    "film",
    "album",
    "university",
    "football",
    "station",
    "river",
    "school",
    "company",
    "genus",
    "village",
    "church",
    "railway",
    "politician",
    "actor",
    "singer",
    "band",
    "novel",
    "species",
)

SELECTIVITY_BANDS: dict[str, tuple[float, float]] = {
    "tight": (0.001, 0.01),
    "medium": (0.02, 0.10),
    "whale": (0.20, 0.40),
}


@dataclass
class PublicFilterQuery:
    query: np.ndarray
    query_id: int
    regime: str
    predicate_type: str
    band: str
    matching_ids: np.ndarray
    n_match: int
    selectivity: float
    spec: dict[str, Any] = field(default_factory=dict)


@dataclass
class PublicDataset:
    name: str
    vectors: np.ndarray
    queries: np.ndarray
    metadata: dict[str, np.ndarray]
    payload_rows: list[dict[str, Any]]
    manifest: dict[str, Any]
    regimes: list[dict[str, Any]]


def default_data_dir() -> Path:
    return Path(__file__).resolve().parents[3] / "data" / "v14_public"


def read_u8bin(path: Path, n_keep: int | None = None) -> np.ndarray:
    with path.open("rb") as fh:
        n, dim = struct.unpack("<ii", fh.read(8))
        take = int(n if n_keep is None else min(n_keep, n))
        raw = np.fromfile(fh, dtype=np.uint8, count=take * dim)
    if raw.size != take * dim:
        raise ValueError(f"{path} truncated: got {raw.size} values, expected {take * dim}")
    return np.ascontiguousarray(raw.reshape(take, dim).astype(np.float32))


def _ids_from_mask(mask: np.ndarray) -> np.ndarray:
    return np.flatnonzero(mask).astype(np.int32)


def _band_for(selectivity: float) -> str | None:
    for name, (lo, hi) in SELECTIVITY_BANDS.items():
        if lo - 1e-12 <= selectivity <= hi + 1e-12:
            return name
    return None


def _pick_value_in_band(values: np.ndarray, band: str) -> tuple[Any, np.ndarray, float] | None:
    n = int(values.shape[0])
    counts = Counter(values.tolist())
    lo, hi = SELECTIVITY_BANDS[band]
    ranked = sorted(counts.items(), key=lambda kv: kv[1])
    best = None
    best_gap = 1e9
    target = 0.5 * (lo + hi)
    for value, count in ranked:
        sel = count / float(n)
        if lo <= sel <= hi:
            gap = abs(sel - target)
            if gap < best_gap:
                best_gap = gap
                mask = values == value
                best = (value, mask, sel)
    return best


def _range_mask(values: np.ndarray, lo: float, hi: float) -> np.ndarray:
    return (values >= lo) & (values <= hi)


def _search_range_band(values: np.ndarray, band: str) -> tuple[float, float, np.ndarray, float] | None:
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return None
    qs = np.quantile(finite, np.linspace(0.0, 1.0, 21))
    lo_t, hi_t = SELECTIVITY_BANDS[band]
    target = 0.5 * (lo_t + hi_t)
    best = None
    best_gap = 1e9
    for i, left in enumerate(qs[:-1]):
        for right in qs[i + 1 :]:
            mask = _range_mask(values, float(left), float(right))
            sel = float(mask.mean())
            if lo_t <= sel <= hi_t:
                gap = abs(sel - target)
                if gap < best_gap:
                    best_gap = gap
                    best = (float(left), float(right), mask, sel)
    return best


def load_dbpedia_100k(data_dir: Path | None = None) -> PublicDataset:
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ImportError("pyarrow is required to read the DBpedia parquet dump") from exc

    root = Path(data_dir) if data_dir is not None else default_data_dir()
    folder = root / "dbpedia100k"
    files = sorted(folder.glob("train-*-of-00003.parquet"))
    if len(files) != 3:
        raise FileNotFoundError(
            f"expected 3 DBpedia parquet shards under {folder}; run scripts/fetch_v14_datasets.py"
        )
    ids: list[str] = []
    titles: list[str] = []
    texts: list[str] = []
    chunks: list[np.ndarray] = []
    for path in files:
        table = pq.read_table(path)
        rows = table.to_pylist()
        for row in rows:
            ids.append(str(row["_id"]))
            titles.append(str(row["title"] or ""))
            texts.append(str(row["text"] or ""))
            chunks.append(np.asarray(row["text-embedding-3-large-1536-embedding"], dtype=np.float32))
    vectors = np.ascontiguousarray(np.vstack(chunks), dtype=np.float32)
    n = int(vectors.shape[0])
    text_len = np.asarray([len(t) for t in texts], dtype=np.int32)
    title_len = np.asarray([len(t) for t in titles], dtype=np.int32)
    first_letter = np.asarray(
        [(title[:1].upper() if title[:1].isalpha() else "#") for title in titles]
    )
    disambig = np.asarray([1 if "(" in ident else 0 for ident in ids], dtype=np.int8)
    tag_bits = np.zeros((n, len(DBPEDIA_TAGS)), dtype=np.uint8)
    payload_rows: list[dict[str, Any]] = []
    for i, (ident, title, text) in enumerate(zip(ids, titles, texts, strict=True)):
        blob = f"{title} {text}".lower()
        tags = []
        for t_i, tag in enumerate(DBPEDIA_TAGS):
            if tag in blob:
                tag_bits[i, t_i] = 1
                tags.append(tag)
        payload_rows.append(
            {
                "text_len": int(text_len[i]),
                "title_len": int(title_len[i]),
                "first_letter": str(first_letter[i]),
                "disambiguated": int(disambig[i]),
                "tags": tags,
            }
        )
    metadata = {
        "text_len": text_len,
        "title_len": title_len,
        "first_letter": first_letter,
        "disambiguated": disambig,
        "tag_bits": tag_bits,
    }
    file_manifest = [
        {"path": str(path), "bytes": path.stat().st_size, "sha256": sha256_file(path)}
        for path in files
    ]
    manifest = {
        "name": "dbpedia-openai3-large-1536-100k",
        "source": (
            "https://huggingface.co/datasets/"
            "Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K"
        ),
        "license": (
            "HuggingFace card does not declare a license field; DBpedia text is CC-BY-SA 3.0; "
            "OpenAI embeddings follow OpenAI terms."
        ),
        "n": n,
        "dim": int(vectors.shape[1]),
        "embedding": "OpenAI text-embedding-3-large, 1536-d, real public vectors",
        "metadata_note": (
            "Categorical/numeric/multi-label attributes are deterministic extracts of the real "
            "public _id/title/text fields (text length, title length, title first letter, URI "
            "disambiguation, keyword tags). They are not randomly generated."
        ),
        "files": file_manifest,
        "query_protocol": (
            "Queries are a deterministic sample of corpus vectors; the query id is excluded "
            "from its own match set so self-hits cannot inflate recall."
        ),
    }
    return PublicDataset(
        name=manifest["name"],
        vectors=vectors,
        queries=vectors,
        metadata=metadata,
        payload_rows=payload_rows,
        manifest=manifest,
        regimes=[],
    )


def load_yfcc_100k(data_dir: Path | None = None) -> PublicDataset:
    root = Path(data_dir) if data_dir is not None else default_data_dir()
    folder = root / "yfcc100k"
    base_path = folder / "base.1M.u8bin"
    meta_path = folder / "base.1M.jsonl"
    query_path = folder / "query.public.100K.u8bin"
    query_meta_path = folder / "query.public.100K.jsonl"
    for path in (base_path, meta_path, query_path, query_meta_path):
        if not path.is_file():
            raise FileNotFoundError(f"missing {path}; run scripts/fetch_v14_datasets.py")
    vectors = read_u8bin(base_path, n_keep=100_000)
    queries = read_u8bin(query_path)
    n = int(vectors.shape[0])
    year = np.full(n, -1, dtype=np.int32)
    month = np.full(n, "", dtype=object)
    camera = np.full(n, "", dtype=object)
    country = np.full(n, "", dtype=object)
    payload_rows: list[dict[str, Any]] = []
    with meta_path.open("r", encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            if i >= n:
                break
            rec = json.loads(line)
            year[i] = int(rec["year"]) if rec.get("year") not in (None, "") else -1
            month[i] = str(rec.get("month") or "")
            camera[i] = str(rec.get("camera") or "")
            country[i] = str(rec.get("country") or "")
            payload_rows.append(
                {
                    "year": int(year[i]),
                    "month": str(month[i]),
                    "camera": str(camera[i]),
                    "country": str(country[i]),
                }
            )
    metadata = {"year": year, "month": month, "camera": camera, "country": country}
    files = [base_path, meta_path, query_path, query_meta_path]
    manifest = {
        "name": "yfcc-100k-filtered",
        "source": "https://comp21storage.z5.web.core.windows.net/yfcc/",
        "license": "CC BY 4.0",
        "n": n,
        "dim": int(vectors.shape[1]),
        "embedding": "BigANN YFCC CLIP uint8 descriptors promoted to FP32, first 100K of the 1M slice",
        "metadata_note": "Real year/month/camera/country fields from the public YFCC filtered JSONL.",
        "files": [
            {"path": str(path), "bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for path in files
        ],
        "query_protocol": "Official BigANN public query CLIP vectors, first Q queries.",
        "n_official_queries": int(queries.shape[0]),
    }
    return PublicDataset(
        name=manifest["name"],
        vectors=vectors,
        queries=queries,
        metadata=metadata,
        payload_rows=payload_rows,
        manifest=manifest,
        regimes=[],
    )


def _add_regime(
    regimes: list[dict[str, Any]],
    *,
    name: str,
    predicate_type: str,
    band: str,
    mask: np.ndarray,
    spec: dict[str, Any],
) -> None:
    n_match = int(mask.sum())
    sel = n_match / float(mask.shape[0])
    regimes.append(
        {
            "name": name,
            "predicate_type": predicate_type,
            "band": band,
            "mask": np.ascontiguousarray(mask.astype(np.uint8)),
            "matching_ids": _ids_from_mask(mask),
            "n_match": n_match,
            "selectivity": sel,
            "spec": spec,
        }
    )


def build_dbpedia_regimes(dataset: PublicDataset) -> list[dict[str, Any]]:
    meta = dataset.metadata
    regimes: list[dict[str, Any]] = []
    tag_bits = meta["tag_bits"]
    tag_sel = tag_bits.mean(axis=0)
    for band in ("tight", "medium", "whale"):
        lo, hi = SELECTIVITY_BANDS[band]
        candidates = [
            (i, float(tag_sel[i]))
            for i in range(len(DBPEDIA_TAGS))
            if lo <= float(tag_sel[i]) <= hi
        ]
        if not candidates:
            continue
        i, sel = min(candidates, key=lambda kv: abs(kv[1] - 0.5 * (lo + hi)))
        mask = tag_bits[:, i] != 0
        _add_regime(
            regimes,
            name=f"tag_{DBPEDIA_TAGS[i]}_{band}",
            predicate_type="equality",
            band=band,
            mask=mask,
            spec={"kind": "tag", "tag": DBPEDIA_TAGS[i], "selectivity": sel},
        )

    # Multi-label AND: rare pair and mid pair.
    pair_stats: list[tuple[int, int, float, np.ndarray]] = []
    for i in range(len(DBPEDIA_TAGS)):
        for j in range(i + 1, len(DBPEDIA_TAGS)):
            mask = (tag_bits[:, i] != 0) & (tag_bits[:, j] != 0)
            pair_stats.append((i, j, float(mask.mean()), mask))
    for band, pred_name in (("tight", "and_tight"), ("medium", "and_medium")):
        lo, hi = SELECTIVITY_BANDS[band]
        hits = [p for p in pair_stats if lo <= p[2] <= hi]
        if not hits:
            target = 0.5 * (lo + hi)
            hits = [min(pair_stats, key=lambda p: abs(p[2] - target))]
        i, j, sel, mask = min(hits, key=lambda p: abs(p[2] - 0.5 * (lo + hi)))
        _add_regime(
            regimes,
            name=f"{pred_name}_{DBPEDIA_TAGS[i]}_{DBPEDIA_TAGS[j]}",
            predicate_type="multilabel_and",
            band=band,
            mask=mask,
            spec={
                "kind": "and_tags",
                "tags": [DBPEDIA_TAGS[i], DBPEDIA_TAGS[j]],
                "selectivity": sel,
            },
        )

    for band in ("tight", "medium"):
        found = _search_range_band(meta["text_len"].astype(np.float64), band)
        if found is None:
            continue
        left, right, mask, sel = found
        letter_pick = _pick_value_in_band(meta["first_letter"], "whale") or _pick_value_in_band(
            meta["first_letter"], "medium"
        )
        if letter_pick is None:
            compound = mask
            spec = {"kind": "range", "field": "text_len", "lo": left, "hi": right}
            pred = "range"
        else:
            letter, letter_mask, _ = letter_pick
            compound = mask & letter_mask
            spec = {
                "kind": "compound_range_category",
                "field": "text_len",
                "lo": left,
                "hi": right,
                "first_letter": str(letter),
            }
            pred = "compound_range_category"
            # If the compound falls out of every band, keep the range alone.
            if _band_for(float(compound.mean())) is None and float(compound.mean()) < 0.001:
                compound = mask
                spec = {"kind": "range", "field": "text_len", "lo": left, "hi": right}
                pred = "range"
        _add_regime(
            regimes,
            name=f"{pred}_{band}",
            predicate_type=pred,
            band=_band_for(float(compound.mean())) or band,
            mask=compound,
            spec=spec,
        )

    whale_letter = _pick_value_in_band(meta["first_letter"], "whale")
    if whale_letter is not None:
        letter, mask, sel = whale_letter
        _add_regime(
            regimes,
            name=f"whale_letter_{letter}",
            predicate_type="equality",
            band="whale",
            mask=mask,
            spec={"kind": "first_letter", "value": str(letter), "selectivity": sel},
        )
    whale_range = _search_range_band(meta["text_len"].astype(np.float64), "whale")
    if whale_range is not None:
        left, right, mask, sel = whale_range
        _add_regime(
            regimes,
            name="text_len_whale",
            predicate_type="range",
            band="whale",
            mask=mask,
            spec={"kind": "range", "field": "text_len", "lo": left, "hi": right, "selectivity": sel},
        )
    if not any(row["band"] == "whale" for row in regimes):
        # Broad OR of the two most common real keyword tags.
        order = list(np.argsort(-tag_sel))
        i, j = int(order[0]), int(order[1])
        mask = (tag_bits[:, i] != 0) | (tag_bits[:, j] != 0)
        sel = float(mask.mean())
        _add_regime(
            regimes,
            name=f"or_whale_{DBPEDIA_TAGS[i]}_{DBPEDIA_TAGS[j]}",
            predicate_type="multilabel_or",
            band=_band_for(sel) or "whale",
            mask=mask,
            spec={
                "kind": "or_tags",
                "tags": [DBPEDIA_TAGS[i], DBPEDIA_TAGS[j]],
                "selectivity": sel,
            },
        )
    return regimes


def build_yfcc_regimes(dataset: PublicDataset) -> list[dict[str, Any]]:
    meta = dataset.metadata
    regimes: list[dict[str, Any]] = []
    for attr, band, pred in (
        ("country", "tight", "equality"),
        ("camera", "medium", "equality"),
        ("camera", "whale", "equality"),
        ("country", "whale", "equality"),
        ("month", "medium", "equality"),
    ):
        picked = _pick_value_in_band(meta[attr], band)
        if picked is None:
            continue
        value, mask, sel = picked
        if isinstance(value, str) and value == "":
            continue
        _add_regime(
            regimes,
            name=f"{attr}_{value}_{band}",
            predicate_type=pred,
            band=band,
            mask=mask,
            spec={
                "kind": attr,
                "value": value if not isinstance(value, np.generic) else value.item(),
                "selectivity": sel,
            },
        )

    # Compound AND of country + camera near medium/tight.
    countries = [c for c, _ in Counter(meta["country"].tolist()).most_common(12) if c]
    cameras = [c for c, _ in Counter(meta["camera"].tolist()).most_common(12) if c]
    pair_best: dict[str, tuple[str, str, np.ndarray, float]] = {}
    n = float(meta["country"].shape[0])
    for country in countries:
        for camera in cameras:
            mask = (meta["country"] == country) & (meta["camera"] == camera)
            sel = float(mask.sum()) / n
            band = _band_for(sel)
            if band in ("tight", "medium") and band not in pair_best:
                pair_best[band] = (country, camera, mask, sel)
    for band, payload in pair_best.items():
        country, camera, mask, sel = payload
        _add_regime(
            regimes,
            name=f"and_{country}_{camera}_{band}",
            predicate_type="multilabel_and",
            band=band,
            mask=mask,
            spec={"kind": "and_country_camera", "country": country, "camera": camera, "selectivity": sel},
        )

    year = meta["year"].astype(np.float64)
    year[year < 0] = np.nan
    for band in ("tight", "medium", "whale"):
        found = _search_range_band(year, band)
        if found is None:
            continue
        left, right, mask, sel = found
        camera_pick = _pick_value_in_band(meta["camera"], "medium")
        if camera_pick is not None and band != "whale":
            camera, camera_mask, _ = camera_pick
            compound = mask & camera_mask
            _add_regime(
                regimes,
                name=f"year_{int(left)}_{int(right)}_camera_{camera}_{band}",
                predicate_type="compound_range_category",
                band=_band_for(float(compound.mean())) or band,
                mask=compound,
                spec={
                    "kind": "year_range_camera",
                    "year_lo": int(left),
                    "year_hi": int(right),
                    "camera": camera,
                    "selectivity": float(compound.mean()),
                },
            )
        else:
            _add_regime(
                regimes,
                name=f"year_{int(left)}_{int(right)}_{band}",
                predicate_type="range",
                band=band,
                mask=mask,
                spec={"kind": "year_range", "year_lo": int(left), "year_hi": int(right), "selectivity": sel},
            )
    return regimes


def materialize_queries(
    dataset: PublicDataset,
    regimes: list[dict[str, Any]],
    *,
    n_queries: int,
    seed: int = 0,
) -> dict[str, list[PublicFilterQuery]]:
    rng = np.random.default_rng(seed)
    out: dict[str, list[PublicFilterQuery]] = {}
    n = int(dataset.vectors.shape[0])
    if dataset.name.startswith("yfcc"):
        q_idx = np.arange(min(n_queries, dataset.queries.shape[0]), dtype=np.int32)
        query_vecs = dataset.queries[q_idx]
        exclude_self = False
    else:
        q_idx = rng.choice(n, size=min(n_queries, n), replace=False).astype(np.int32)
        query_vecs = dataset.vectors[q_idx]
        exclude_self = True
    for regime in regimes:
        rows: list[PublicFilterQuery] = []
        base_ids = np.asarray(regime["matching_ids"], dtype=np.int32)
        for qi, qid in enumerate(q_idx.tolist()):
            ids = base_ids
            if exclude_self and ids.size and int(qid) < n:
                ids = ids[ids != int(qid)]
            rows.append(
                PublicFilterQuery(
                    query=np.ascontiguousarray(query_vecs[qi], dtype=np.float32),
                    query_id=int(qid),
                    regime=str(regime["name"]),
                    predicate_type=str(regime["predicate_type"]),
                    band=str(regime["band"]),
                    matching_ids=ids,
                    n_match=int(ids.size),
                    selectivity=float(ids.size) / float(n),
                    spec=dict(regime["spec"]),
                )
            )
        out[str(regime["name"])] = rows
    return out


def qdrant_filter_from_spec(spec: dict[str, Any]) -> dict[str, Any]:
    kind = spec.get("kind")
    if kind == "tag":
        return {"must": [{"key": "tags", "match": {"value": spec["tag"]}}]}
    if kind == "and_tags":
        return {
            "must": [{"key": "tags", "match": {"value": tag}} for tag in spec["tags"]],
        }
    if kind == "or_tags":
        return {
            "should": [{"key": "tags", "match": {"value": tag}} for tag in spec["tags"]],
        }
    if kind == "first_letter":
        return {"must": [{"key": "first_letter", "match": {"value": spec["value"]}}]}
    if kind == "range":
        return {
            "must": [
                {
                    "key": spec["field"],
                    "range": {"gte": spec["lo"], "lte": spec["hi"]},
                }
            ]
        }
    if kind == "compound_range_category":
        return {
            "must": [
                {"key": spec["field"], "range": {"gte": spec["lo"], "lte": spec["hi"]}},
                {"key": "first_letter", "match": {"value": spec["first_letter"]}},
            ]
        }
    if kind in ("country", "camera", "month"):
        return {"must": [{"key": kind, "match": {"value": spec["value"]}}]}
    if kind == "and_country_camera":
        return {
            "must": [
                {"key": "country", "match": {"value": spec["country"]}},
                {"key": "camera", "match": {"value": spec["camera"]}},
            ]
        }
    if kind == "year_range":
        return {"must": [{"key": "year", "range": {"gte": spec["year_lo"], "lte": spec["year_hi"]}}]}
    if kind == "year_range_camera":
        return {
            "must": [
                {"key": "year", "range": {"gte": spec["year_lo"], "lte": spec["year_hi"]}},
                {"key": "camera", "match": {"value": spec["camera"]}},
            ]
        }
    raise ValueError(f"unsupported Qdrant filter spec: {spec}")
