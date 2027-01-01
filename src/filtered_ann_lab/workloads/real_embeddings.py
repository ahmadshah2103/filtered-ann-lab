"""Download and subset genuine public embedding datasets (no auth)."""

from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

import numpy as np

from filtered_ann_lab.workloads.vectors import ClusteredDataset, _l2_normalize

PUBLIC_MIRRORS: tuple[dict[str, str], ...] = (
    {
        "name": "glove-100-angular",
        "url": "https://ann-benchmarks.com/glove-100-angular.hdf5",
        "metric": "angular",
    },
    {
        "name": "sift-128-euclidean",
        "url": "https://ann-benchmarks.com/sift-128-euclidean.hdf5",
        "metric": "euclidean",
    },
    {
        "name": "glove-200-angular",
        "url": "https://ann-benchmarks.com/glove-200-angular.hdf5",
        "metric": "angular",
    },
)

DEFAULT_CACHE_DIR = Path(os.environ.get("FILTERED_ANN_DATA", "/tmp/ann-data"))
USER_AGENT = "filtered-ann-lab/0.6 (research; +https://github.com)"


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def download_file(url: str, dest: Path, timeout: int = 120) -> Path:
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


def _require_h5py():
    try:
        import h5py
    except ImportError as exc:
        raise ImportError(
            "h5py is required to read ann-benchmarks HDF5 files. "
            "Install with: pip install h5py"
        ) from exc
    return h5py


def load_hdf5_subset(
    path: Path,
    *,
    n_vectors: int = 50_000,
    n_queries: int = 50,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray, dict]:
    """Deterministic prefix subset of train vectors and held-out test queries."""
    h5py = _require_h5py()
    with h5py.File(path, "r") as fh:
        train = np.asarray(fh["train"], dtype=np.float32)
        test = np.asarray(fh["test"], dtype=np.float32)
        distance = str(fh.attrs.get("distance", "unknown"))
    if train.ndim != 2 or test.ndim != 2:
        raise ValueError(f"{path} train/test must be 2-D")
    if train.shape[0] < n_vectors:
        raise ValueError(f"{path} has {train.shape[0]} train vectors, need {n_vectors}")
    if test.shape[0] < n_queries:
        raise ValueError(f"{path} has {test.shape[0]} test queries, need {n_queries}")
    rng = np.random.default_rng(seed)
    # Prefix is deterministic and independent of RNG; RNG is reserved for any
    # future shuffle. Using the first n_vectors / n_queries keeps the subset
    # identical across machines.
    _ = rng
    vectors = _l2_normalize(train[:n_vectors])
    queries = _l2_normalize(test[:n_queries])
    info = {
        "source_train_count": int(train.shape[0]),
        "source_test_count": int(test.shape[0]),
        "source_dim": int(train.shape[1]),
        "distance": distance,
        "subset_n": int(n_vectors),
        "subset_q": int(n_queries),
        "unit_normalized": True,
    }
    return vectors, queries, info


def dataset_from_vectors(
    vectors: np.ndarray,
    queries: np.ndarray,
    *,
    seed: int = 0,
    kind: str = "real_public",
) -> ClusteredDataset:
    """Wrap real embeddings in the ClusteredDataset shape used by workloads.

    Cluster labels are a cheap random-projection binning so fallback predicate
    paths still have labels; query-time candidate rows use vector geometry.
    """
    n, dim = vectors.shape
    n_clusters = int(max(8, min(256, round(np.sqrt(n)))))
    rng = np.random.default_rng(seed)
    axis = rng.normal(size=dim).astype(np.float32)
    axis = axis / max(float(np.linalg.norm(axis)), 1e-12)
    scores = vectors @ axis
    edges = np.quantile(scores, np.linspace(0.0, 1.0, n_clusters + 1))
    labels = np.clip(np.searchsorted(edges[1:-1], scores, side="right"), 0, n_clusters - 1)
    q_scores = queries @ axis
    query_labels = np.clip(
        np.searchsorted(edges[1:-1], q_scores, side="right"), 0, n_clusters - 1
    )
    centers = np.zeros((n_clusters, dim), dtype=np.float32)
    for c in range(n_clusters):
        members = vectors[labels == c]
        if members.size:
            centers[c] = members.mean(axis=0)
        else:
            centers[c] = vectors[c % n]
    centers = _l2_normalize(centers)
    return ClusteredDataset(
        vectors=np.ascontiguousarray(vectors, dtype=np.float32),
        queries=np.ascontiguousarray(queries, dtype=np.float32),
        labels=labels.astype(np.int32),
        query_labels=query_labels.astype(np.int32),
        centers=centers,
        n_clusters=n_clusters,
        seed=seed,
        kind=kind,
    )


def try_load_public_embeddings(
    *,
    n_vectors: int = 50_000,
    n_queries: int = 50,
    seed: int = 0,
    cache_dir: Path | None = None,
    mirrors: tuple[dict[str, str], ...] = PUBLIC_MIRRORS,
) -> tuple[ClusteredDataset, dict]:
    """Try public mirrors in order. Raises RuntimeError if none succeed."""
    cache = Path(cache_dir) if cache_dir is not None else DEFAULT_CACHE_DIR
    errors: list[str] = []
    for mirror in mirrors:
        url = mirror["url"]
        name = mirror["name"]
        dest = cache / f"{name}.hdf5"
        try:
            download_file(url, dest)
            checksum = sha256_file(dest)
            vectors, queries, info = load_hdf5_subset(
                dest, n_vectors=n_vectors, n_queries=n_queries, seed=seed
            )
            dataset = dataset_from_vectors(
                vectors, queries, seed=seed, kind=f"real:{name}"
            )
            meta = {
                "dataset_name": name,
                "source_url": url,
                "local_path": str(dest),
                "sha256": checksum,
                "file_bytes": int(dest.stat().st_size),
                "n_vectors": int(dataset.n),
                "dim": int(dataset.dim),
                "n_queries": int(dataset.queries.shape[0]),
                "metric": mirror.get("metric", info.get("distance")),
                **info,
            }
            return dataset, meta
        except Exception as exc:  # noqa: BLE001 — try the next public mirror
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
    raise RuntimeError(
        "Failed to download a genuine public embedding dataset. Attempts:\n"
        + "\n".join(errors)
    )


__all__ = [
    "DEFAULT_CACHE_DIR",
    "PUBLIC_MIRRORS",
    "dataset_from_vectors",
    "download_file",
    "load_hdf5_subset",
    "sha256_file",
    "try_load_public_embeddings",
]
