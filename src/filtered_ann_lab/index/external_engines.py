"""Real external filtered-ANN engines used by the v14 head-to-head suite."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

from filtered_ann_lab.index.hnsw import SearchStats


def _as_f32(vectors: np.ndarray) -> np.ndarray:
    return np.ascontiguousarray(vectors, dtype=np.float32)


def _bitmap_bytes(mask: np.ndarray) -> np.ndarray:
    bits = np.ascontiguousarray(mask.astype(np.uint8))
    return np.packbits(bits, bitorder="little")


class FaissFlatIdSelector:
    name = "FAISS-Flat-IDSelector"

    def __init__(self, vectors: np.ndarray) -> None:
        import faiss

        self.faiss = faiss
        self.vectors = _as_f32(vectors)
        self.index = faiss.IndexFlatL2(int(self.vectors.shape[1]))
        t0 = time.perf_counter()
        self.index.add(self.vectors)
        self.build_wall_s = time.perf_counter() - t0
        self.n = int(self.vectors.shape[0])

    def search(self, query: np.ndarray, matching_ids: np.ndarray, k: int = 10):
        mask = np.zeros(self.n, dtype=np.uint8)
        if matching_ids.size:
            mask[np.asarray(matching_ids, dtype=np.int32)] = 1
        packed = _bitmap_bytes(mask)
        sel = self.faiss.IDSelectorBitmap(packed)
        params = self.faiss.SearchParameters()
        params.sel = sel
        q = _as_f32(query.reshape(1, -1))
        kk = min(int(k), int(matching_ids.size))
        if kk <= 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        dists, ids = self.index.search(q, kk, params=params)
        keep = ids[0] >= 0
        return ids[0][keep].astype(np.int32), dists[0][keep].astype(np.float64), SearchStats()

    def disk_bytes(self, path: Path) -> int:
        self.faiss.write_index(self.index, str(path))
        return int(path.stat().st_size)


class FaissIvfIdSelector:
    name = "FAISS-IVF-IDSelector"

    def __init__(self, vectors: np.ndarray, *, nlist: int | None = None, nprobe: int = 32) -> None:
        import faiss

        self.faiss = faiss
        self.vectors = _as_f32(vectors)
        n, dim = self.vectors.shape
        self.nlist = int(nlist or max(32, int(round(np.sqrt(n)))))
        quantizer = faiss.IndexFlatL2(dim)
        self.index = faiss.IndexIVFFlat(quantizer, dim, self.nlist, faiss.METRIC_L2)
        t0 = time.perf_counter()
        self.index.train(self.vectors)
        self.index.add(self.vectors)
        self.build_wall_s = time.perf_counter() - t0
        self.index.nprobe = int(nprobe)
        self.nprobe = int(nprobe)
        self.n = int(n)
        self.name = f"FAISS-IVF-IDSelector-nprobe{self.nprobe}"

    def search(self, query: np.ndarray, matching_ids: np.ndarray, k: int = 10):
        mask = np.zeros(self.n, dtype=np.uint8)
        if matching_ids.size:
            mask[np.asarray(matching_ids, dtype=np.int32)] = 1
        packed = _bitmap_bytes(mask)
        sel = self.faiss.IDSelectorBitmap(packed)
        params = self.faiss.SearchParametersIVF()
        params.sel = sel
        params.nprobe = self.nprobe
        self.index.nprobe = self.nprobe
        q = _as_f32(query.reshape(1, -1))
        kk = min(int(k), max(int(matching_ids.size), 1))
        if matching_ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        dists, ids = self.index.search(q, min(kk, int(k)), params=params)
        keep = ids[0] >= 0
        return ids[0][keep].astype(np.int32), dists[0][keep].astype(np.float64), SearchStats()

    def disk_bytes(self, path: Path) -> int:
        self.faiss.write_index(self.index, str(path))
        return int(path.stat().st_size)


class FaissHnswIdSelector:
    name = "FAISS-HNSW-IDSelector"

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        m: int = 16,
        ef_construction: int = 128,
        ef_search: int = 128,
    ) -> None:
        import faiss

        self.faiss = faiss
        self.vectors = _as_f32(vectors)
        self.index = faiss.IndexHNSWFlat(int(self.vectors.shape[1]), int(m))
        self.index.hnsw.efConstruction = int(ef_construction)
        self.index.hnsw.efSearch = int(ef_search)
        t0 = time.perf_counter()
        self.index.add(self.vectors)
        self.build_wall_s = time.perf_counter() - t0
        self.n = int(self.vectors.shape[0])
        self.ef_search = int(ef_search)

    def search(self, query: np.ndarray, matching_ids: np.ndarray, k: int = 10):
        mask = np.zeros(self.n, dtype=np.uint8)
        if matching_ids.size:
            mask[np.asarray(matching_ids, dtype=np.int32)] = 1
        packed = _bitmap_bytes(mask)
        sel = self.faiss.IDSelectorBitmap(packed)
        params = self.faiss.SearchParametersHNSW()
        params.sel = sel
        params.efSearch = self.ef_search
        q = _as_f32(query.reshape(1, -1))
        if matching_ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        dists, ids = self.index.search(q, int(k), params=params)
        keep = ids[0] >= 0
        return ids[0][keep].astype(np.int32), dists[0][keep].astype(np.float64), SearchStats()

    def disk_bytes(self, path: Path) -> int:
        self.faiss.write_index(self.index, str(path))
        return int(path.stat().st_size)


class HnswlibFiltered:
    name = "hnswlib-filter"

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        m: int = 16,
        ef_construction: int = 128,
        ef_search: int = 128,
    ) -> None:
        import hnswlib

        self.vectors = _as_f32(vectors)
        n, dim = self.vectors.shape
        self.index = hnswlib.Index(space="l2", dim=int(dim))
        t0 = time.perf_counter()
        self.index.init_index(max_elements=int(n), ef_construction=int(ef_construction), M=int(m))
        self.index.add_items(self.vectors, np.arange(n, dtype=np.int32))
        self.build_wall_s = time.perf_counter() - t0
        self.index.set_ef(int(ef_search))
        self.index.set_num_threads(1)
        self.n = int(n)
        self._mask = np.zeros(self.n, dtype=np.uint8)

    def search(self, query: np.ndarray, matching_ids: np.ndarray, k: int = 10):
        self._mask.fill(0)
        if matching_ids.size:
            self._mask[np.asarray(matching_ids, dtype=np.int32)] = 1
        if matching_ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        labels, dists = self.index.knn_query(
            _as_f32(query.reshape(1, -1)),
            k=min(int(k), int(matching_ids.size)),
            filter=lambda idx: bool(self._mask[int(idx)]),
        )
        return labels[0].astype(np.int32), dists[0].astype(np.float64), SearchStats()

    def disk_bytes(self, path: Path) -> int:
        self.index.save_index(str(path))
        return int(path.stat().st_size)


class UsearchOverfetchFiltered:
    """USearch 2.26 Python API has no native predicate; over-fetch then keep matches."""

    name = "usearch-overfetch-filter"

    def __init__(self, vectors: np.ndarray, *, connectivity: int = 16, expansion: int = 128) -> None:
        from usearch.index import Index

        self.vectors = _as_f32(vectors)
        n, dim = self.vectors.shape
        self.index = Index(ndim=int(dim), metric="l2sq", connectivity=int(connectivity))
        t0 = time.perf_counter()
        self.index.add(np.arange(n, dtype=np.uint64), self.vectors)
        self.build_wall_s = time.perf_counter() - t0
        self.index.expansion_search = int(expansion)
        self.n = int(n)
        self._mask = np.zeros(self.n, dtype=np.uint8)

    def search(self, query: np.ndarray, matching_ids: np.ndarray, k: int = 10):
        self._mask.fill(0)
        if matching_ids.size:
            self._mask[np.asarray(matching_ids, dtype=np.int32)] = 1
        if matching_ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        want = min(self.n, max(int(k) * 32, 256, int(k)))
        kept_ids: list[int] = []
        kept_d: list[float] = []
        while True:
            matches = self.index.search(_as_f32(query), want, threads=1)
            kept_ids = []
            kept_d = []
            for key, dist in zip(matches.keys, matches.distances, strict=False):
                idx = int(key)
                if 0 <= idx < self.n and self._mask[idx]:
                    kept_ids.append(idx)
                    kept_d.append(float(dist))
                    if len(kept_ids) >= int(k):
                        break
            if len(kept_ids) >= int(k) or want >= self.n:
                break
            want = min(self.n, want * 2)
        return (
            np.asarray(kept_ids[:k], dtype=np.int32),
            np.asarray(kept_d[:k], dtype=np.float64),
            SearchStats(),
        )

    def disk_bytes(self, path: Path) -> int:
        self.index.save(str(path))
        return int(path.stat().st_size)


class QdrantNativeFiltered:
    name = "Qdrant-native"

    def __init__(
        self,
        vectors: np.ndarray,
        payload_rows: list[dict[str, Any]],
        *,
        binary: Path,
        work_dir: Path,
        collection: str,
    ) -> None:
        self.vectors = _as_f32(vectors)
        self.payload_rows = payload_rows
        self.binary = Path(binary)
        self.work_dir = Path(work_dir)
        self.collection = collection
        self.n = int(self.vectors.shape[0])
        self.dim = int(self.vectors.shape[1])
        self.proc: subprocess.Popen[str] | None = None
        self.port = 6333
        self.build_wall_s = 0.0
        self.base = f"http://127.0.0.1:{self.port}"

    def _req(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
        if not raw:
            return {}
        text = raw.decode("utf-8")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"status": text}

    def start(self) -> None:
        self.work_dir.mkdir(parents=True, exist_ok=True)
        storage = self.work_dir / "storage"
        storage.mkdir(parents=True, exist_ok=True)
        config_path = self.work_dir / "config.yaml"
        config_path.write_text(
            "\n".join(
                [
                    "log_level: WARN",
                    "storage:",
                    f"  storage_path: {storage}",
                    "service:",
                    "  host: 127.0.0.1",
                    f"  http_port: {self.port}",
                    f"  grpc_port: {self.port + 1}",
                    "telemetry_disabled: true",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        log = (self.work_dir / "qdrant.log").open("w", encoding="utf-8")
        self.proc = subprocess.Popen(
            [str(self.binary), "--config-path", str(config_path), "--disable-telemetry"],
            cwd=str(self.work_dir),
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        )
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                self._req("GET", "/readyz")
                return
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
                time.sleep(0.1)
        raise RuntimeError("Qdrant native binary did not become ready")

    def build(self) -> None:
        t0 = time.perf_counter()
        try:
            self._req("DELETE", f"/collections/{self.collection}")
        except urllib.error.HTTPError:
            pass
        self._req(
            "PUT",
            f"/collections/{self.collection}",
            {
                "vectors": {"size": self.dim, "distance": "Euclid"},
                "hnsw_config": {"m": 16, "ef_construct": 128},
            },
        )
        batch = 256
        for start in range(0, self.n, batch):
            end = min(self.n, start + batch)
            points = []
            for i in range(start, end):
                points.append(
                    {
                        "id": i,
                        "vector": self.vectors[i].tolist(),
                        "payload": self.payload_rows[i],
                    }
                )
            self._req(
                "PUT",
                f"/collections/{self.collection}/points?wait=true",
                {"points": points},
            )
        # Payload indexes for the real attributes used by the suite.
        sample = self.payload_rows[0] if self.payload_rows else {}
        for key, value in sample.items():
            schema = "keyword"
            if isinstance(value, bool):
                schema = "bool"
            elif isinstance(value, int):
                schema = "integer"
            elif isinstance(value, float):
                schema = "float"
            elif isinstance(value, list):
                schema = "keyword"
            self._req(
                "PUT",
                f"/collections/{self.collection}/index?wait=true",
                {"field_name": key, "field_schema": schema},
            )
        self.build_wall_s = time.perf_counter() - t0

    def search_filtered(self, query: np.ndarray, qdrant_filter: dict[str, Any], k: int = 10):
        body = {
            "vector": _as_f32(query).tolist(),
            "limit": int(k),
            "filter": qdrant_filter,
            "params": {"hnsw_ef": 128, "exact": False},
            "with_payload": False,
        }
        out = self._req("POST", f"/collections/{self.collection}/points/search", body)
        hits = out.get("result") or []
        ids = np.asarray([int(hit["id"]) for hit in hits], dtype=np.int32)
        dists = np.asarray([float(hit["score"]) for hit in hits], dtype=np.float64)
        return ids, dists, SearchStats()

    def disk_bytes(self) -> int:
        storage = self.work_dir / "storage"
        if not storage.exists():
            return 0
        total = 0
        for path in storage.rglob("*"):
            if path.is_file():
                total += path.stat().st_size
        return int(total)

    def close(self) -> None:
        if self.proc is not None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            self.proc = None


class AcornCliFiltered:
    name = "ACORN"

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        binary: Path,
        work_dir: Path,
        gamma: int,
        m: int = 32,
        ef_search: int = 64,
    ) -> None:
        self.vectors = _as_f32(vectors)
        self.binary = Path(binary)
        self.work_dir = Path(work_dir)
        self.gamma = int(gamma)
        self.m = int(m)
        self.ef_search = int(ef_search)
        self.n = int(self.vectors.shape[0])
        self.dim = int(self.vectors.shape[1])
        self.m_beta = self.m if self.gamma > 1 else self.m * 2
        self.name = "ACORN-gamma" if self.gamma > 1 else "ACORN-1"
        self.build_wall_s = 0.0
        self.index_path = self.work_dir / f"{self.name}.acorn"
        self.vec_path = self.work_dir / "vectors.f32"
        self.proc: subprocess.Popen[bytes] | None = None

    def build(self) -> None:
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.vectors.tofile(self.vec_path)
        t0 = time.perf_counter()
        subprocess.run(
            [
                str(self.binary),
                "build",
                str(self.vec_path),
                str(self.n),
                str(self.dim),
                str(self.index_path),
                str(self.m),
                str(self.gamma),
                str(self.m_beta),
            ],
            check=True,
        )
        self.build_wall_s = time.perf_counter() - t0
        self.proc = subprocess.Popen(
            [str(self.binary), "serve", str(self.index_path), str(self.n), str(self.dim)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert self.proc.stdout is not None
        ready = self.proc.stdout.readline().decode("utf-8").strip()
        if ready != "READY":
            err = b""
            if self.proc.stderr is not None:
                err = self.proc.stderr.read()
            raise RuntimeError(f"ACORN serve failed to start: {ready} {err!r}")

    def search_mask(self, query: np.ndarray, mask: np.ndarray, k: int = 10):
        if self.proc is None or self.proc.stdin is None or self.proc.stdout is None:
            raise RuntimeError("ACORN serve process is not running")
        self.proc.stdin.write(f"SEARCH {int(k)} {int(self.ef_search)}\n".encode())
        self.proc.stdin.write(_as_f32(query).tobytes())
        self.proc.stdin.write(np.ascontiguousarray(mask.astype(np.uint8)).tobytes())
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        payload = json.loads(line.decode("utf-8"))
        ids = np.asarray(payload["ids"], dtype=np.int32)
        dists = np.asarray(payload["dists"], dtype=np.float64)
        keep = ids >= 0
        return ids[keep], dists[keep], SearchStats()

    def disk_bytes(self) -> int:
        return int(self.index_path.stat().st_size) if self.index_path.is_file() else 0

    def close(self) -> None:
        if self.proc is None:
            return
        try:
            if self.proc.stdin is not None:
                self.proc.stdin.write(b"QUIT\n")
                self.proc.stdin.flush()
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()
        self.proc = None


def find_qdrant_binary() -> Path | None:
    env = os.environ.get("QDRANT_BIN")
    candidates = [
        Path(env) if env else None,
        Path("/tmp/v14_ext/qdrant-musl/qdrant"),
        Path("/tmp/v14_ext/qdrant"),
        Path(shutil.which("qdrant") or ""),
    ]
    for path in candidates:
        if path and path.is_file() and os.access(path, os.X_OK):
            return path
    return None


def find_acorn_binary() -> Path | None:
    env = os.environ.get("ACORN_V14_BIN")
    candidates = [
        Path(env) if env else None,
        Path("/tmp/v14_ext/acorn_v14_cli"),
        Path(__file__).resolve().parents[3] / "scripts" / "acorn_v14_cli",
    ]
    for path in candidates:
        if path and path.is_file() and os.access(path, os.X_OK):
            return path
    return None
