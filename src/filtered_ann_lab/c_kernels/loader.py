"""Compile and bind the self-contained C99 filtered-ANN shared library."""

from __future__ import annotations

import ctypes
import os
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np

_LIB = None
_LIB_PATH: Path | None = None
_COMPILE_SECONDS = 0.0
_COMPILE_FLAGS = ""

SOURCE_PATH = Path(__file__).with_name("filtered_ann_c99.c")
IVF_SOURCE_PATH = Path(__file__).with_name("mask_switched_ivf.c")


def _cache_dir() -> Path:
    override = os.environ.get("FILTERED_ANN_C99_CACHE")
    if override:
        path = Path(override)
    else:
        path = Path(tempfile.gettempdir()) / "filtered_ann_c99"
    path.mkdir(parents=True, exist_ok=True)
    return path


def compile_c99_library(force: bool = False) -> Path:
    """Compile the C99 source with gcc -O3. Tries -march=native, then portable."""
    global _COMPILE_SECONDS, _COMPILE_FLAGS
    src = SOURCE_PATH
    ivf_src = IVF_SOURCE_PATH
    if not src.is_file():
        raise FileNotFoundError(f"missing C99 source {src}")
    if not ivf_src.is_file():
        raise FileNotFoundError(f"missing C99 source {ivf_src}")
    out = _cache_dir() / "libfiltered_ann_c99.so"
    newest_src = max(src.stat().st_mtime, ivf_src.stat().st_mtime)
    if out.is_file() and not force and out.stat().st_mtime >= newest_src:
        if not _COMPILE_FLAGS:
            _COMPILE_FLAGS = "-O3 -march=native -shared -fPIC -std=c99"
        return out
    gcc = os.environ.get("CC", "gcc")
    attempts = (
        [
            gcc,
            "-O3",
            "-march=native",
            "-shared",
            "-fPIC",
            "-std=c99",
            "-o",
            str(out),
            str(src),
            str(ivf_src),
            "-lm",
        ],
        [
            gcc,
            "-O3",
            "-shared",
            "-fPIC",
            "-std=c99",
            "-o",
            str(out),
            str(src),
            str(ivf_src),
            "-lm",
        ],
    )
    last_err = ""
    t0 = time.perf_counter()
    for cmd in attempts:
        try:
            proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
        except OSError as exc:
            last_err = str(exc)
            continue
        if proc.returncode == 0 and out.is_file():
            _COMPILE_SECONDS = time.perf_counter() - t0
            _COMPILE_FLAGS = " ".join(cmd[1:-5])
            return out
        last_err = (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()
    raise RuntimeError(f"failed to compile C99 kernels: {last_err}")


def compile_seconds() -> float:
    return float(_COMPILE_SECONDS)


def compile_flags() -> str:
    return str(_COMPILE_FLAGS)


ISA_FLAG_NAMES = (
    (1, "AVX2"),
    (2, "AVX512"),
    (4, "FMA"),
    (8, "POPCNT"),
    (16, "FASTSCAN_AVX2"),
)


def isa_flags() -> int:
    lib = load_c99_library()
    return int(lib.fa_get_isa_flags())


def isa_flag_names(flags: int | None = None) -> list[str]:
    value = isa_flags() if flags is None else int(flags)
    return [name for bit, name in ISA_FLAG_NAMES if value & bit]


def fastscan_uses_avx2() -> bool:
    lib = load_c99_library()
    return bool(lib.fa_fastscan_uses_avx2())


def isa_report() -> dict[str, object]:
    flags = isa_flags()
    return {
        "isa_flags": flags,
        "isa_flag_names": isa_flag_names(flags),
        "fastscan_uses_avx2": fastscan_uses_avx2(),
        "c99_compile_flags": compile_flags(),
    }


def load_c99_library():
    global _LIB, _LIB_PATH
    if _LIB is not None:
        return _LIB
    path = compile_c99_library()
    lib = ctypes.CDLL(str(path))
    lib.fa_c99_abi_version.restype = ctypes.c_int
    lib.fa_engine_create.restype = ctypes.c_void_p
    lib.fa_engine_create.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    lib.fa_engine_free.argtypes = [ctypes.c_void_p]
    lib.fa_engine_set_vectors.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_engine_set_graph.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.fa_engine_set_binary.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_engine_set_sq4.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_engine_entry.restype = ctypes.c_int
    lib.fa_engine_entry.argtypes = [ctypes.c_void_p]
    lib.fa_engine_max_level.restype = ctypes.c_int
    lib.fa_engine_max_level.argtypes = [ctypes.c_void_p]
    lib.fa_pack_binary.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    lib.fa_compute_sq4_params.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_pack_sq4.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_hnsw_build.restype = ctypes.c_int
    lib.fa_hnsw_build.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
    common_scan = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_exact_scan.restype = ctypes.c_int
    lib.fa_exact_scan.argtypes = common_scan
    lib.fa_upfront_binary.restype = ctypes.c_int
    lib.fa_upfront_binary.argtypes = common_scan[:5] + [ctypes.c_int] + common_scan[5:]
    lib.fa_upfront_sq4.restype = ctypes.c_int
    lib.fa_upfront_sq4.argtypes = common_scan[:5] + [ctypes.c_int] + common_scan[5:]
    lib.fa_upfront_sq4_fastscan.restype = ctypes.c_int
    lib.fa_upfront_sq4_fastscan.argtypes = common_scan[:5] + [ctypes.c_int] + common_scan[5:]
    lib.fa_get_isa_flags.restype = ctypes.c_int
    lib.fa_fastscan_uses_avx2.restype = ctypes.c_int
    lib.fa_sq4_scalar_scores.restype = ctypes.c_int
    lib.fa_sq4_scalar_scores.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
    ]
    lib.fa_sq4_fastscan_scores.restype = ctypes.c_int
    lib.fa_sq4_fastscan_scores.argtypes = lib.fa_sq4_scalar_scores.argtypes
    lib.fa_fastscan_block_parity.restype = ctypes.c_int
    lib.fa_fastscan_block_parity.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_pack_sq4_fastscan.argtypes = [ctypes.c_void_p]
    lib.fa_unfiltered_search.restype = ctypes.c_int
    lib.fa_unfiltered_search.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_bitset_search.restype = ctypes.c_int
    lib.fa_bitset_search.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_budget_search.restype = ctypes.c_int
    lib.fa_budget_search.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_ivf_default_k.restype = ctypes.c_int
    lib.fa_ivf_default_k.argtypes = [ctypes.c_int]
    lib.fa_ivf_create.restype = ctypes.c_void_p
    lib.fa_ivf_create.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
    lib.fa_ivf_free.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_set_vectors.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_ivf_build.restype = ctypes.c_int
    lib.fa_ivf_build.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.fa_ivf_k_clusters.restype = ctypes.c_int
    lib.fa_ivf_k_clusters.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_copy_offsets.restype = ctypes.c_int
    lib.fa_ivf_copy_offsets.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_ivf_copy_reorder.restype = ctypes.c_int
    lib.fa_ivf_copy_reorder.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_ivf_copy_centroids.restype = ctypes.c_int
    lib.fa_ivf_copy_centroids.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_ivf_copy_sq4.restype = ctypes.c_int
    lib.fa_ivf_copy_sq4.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_ivf_fs_nbytes.restype = ctypes.c_int
    lib.fa_ivf_fs_nbytes.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_copy_fs.restype = ctypes.c_int
    lib.fa_ivf_copy_fs.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.fa_ivf_cluster_popcount.restype = ctypes.c_int
    lib.fa_ivf_cluster_popcount.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
    lib.fa_ivf_search.restype = ctypes.c_int
    lib.fa_ivf_search.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_float,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    lib.fa_ivf_score_cluster_kernels.restype = ctypes.c_int
    lib.fa_ivf_score_cluster_kernels.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
    ]
    lib.fa_ivf_last_nprobe.restype = ctypes.c_int
    lib.fa_ivf_last_nprobe.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_last_survivors.restype = ctypes.c_int
    lib.fa_ivf_last_survivors.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_last_fastscan_clusters.restype = ctypes.c_int
    lib.fa_ivf_last_fastscan_clusters.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_last_sparse_clusters.restype = ctypes.c_int
    lib.fa_ivf_last_sparse_clusters.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_last_empty_skips.restype = ctypes.c_int
    lib.fa_ivf_last_empty_skips.argtypes = [ctypes.c_void_p]
    lib.fa_ivf_index_nbytes.restype = ctypes.c_int
    lib.fa_ivf_index_nbytes.argtypes = [ctypes.c_void_p]
    abi = int(lib.fa_c99_abi_version())
    if abi != 10:
        raise RuntimeError(f"unexpected C99 ABI version {abi}")
    _LIB = lib
    _LIB_PATH = path
    return lib


def _ptr(arr: np.ndarray):
    return arr.ctypes.data_as(ctypes.c_void_p)


class C99Engine:
    """Owns graph/sidecar buffers and a compiled C99 engine handle."""

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        m: int = 16,
        max_level_cap: int = 8,
        build_graph: bool = True,
        ef_construction: int = 200,
        seed: int = 0,
    ) -> None:
        self.lib = load_c99_library()
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.n = int(self.vectors.shape[0])
        self.dim = int(self.vectors.shape[1])
        self.m = int(m)
        self.m_max0 = self.m * 2
        self.max_level_cap = int(max_level_cap)
        self.n_words = (self.dim + 63) // 64
        self.sq4_stride = (self.dim + 1) // 2
        self.neigh0 = np.full((self.n, self.m_max0), -1, dtype=np.int32)
        self.deg0 = np.zeros(self.n, dtype=np.int32)
        self.neigh_u = np.full((self.max_level_cap, self.n, self.m), -1, dtype=np.int32)
        self.deg_u = np.zeros((self.max_level_cap, self.n), dtype=np.int32)
        self.levels = np.zeros(self.n, dtype=np.int32)
        self.binary = np.zeros((self.n, self.n_words), dtype=np.uint64)
        self.sq4 = np.zeros((self.n, self.sq4_stride), dtype=np.uint8)
        self.n_fs_blocks = (self.n + 31) // 32
        self.sq4_fs_nbytes = int(self.n_fs_blocks * self.sq4_stride * 32)
        self.vmin = np.zeros(self.dim, dtype=np.float32)
        self.scale = np.ones(self.dim, dtype=np.float32)
        self.sidecar_build_wall_s = 0.0
        self.sidecar_build_cpu_s = 0.0
        self.entry_point = -1
        self.max_level = -1
        self._handle = self.lib.fa_engine_create(self.n, self.dim, self.m, self.max_level_cap)
        if not self._handle:
            raise RuntimeError("fa_engine_create failed")
        self.lib.fa_engine_set_vectors(self._handle, _ptr(self.vectors))
        self.lib.fa_engine_set_graph(
            self._handle,
            _ptr(self.neigh0),
            _ptr(self.deg0),
            _ptr(self.neigh_u),
            _ptr(self.deg_u),
            _ptr(self.levels),
            -1,
            -1,
        )
        sidecar_t0 = time.perf_counter()
        sidecar_c0 = time.process_time()
        self.lib.fa_pack_binary(_ptr(self.vectors), self.n, self.dim, _ptr(self.binary))
        self.lib.fa_compute_sq4_params(
            _ptr(self.vectors), self.n, self.dim, _ptr(self.vmin), _ptr(self.scale)
        )
        self.lib.fa_pack_sq4(
            _ptr(self.vectors),
            self.n,
            self.dim,
            _ptr(self.vmin),
            _ptr(self.scale),
            _ptr(self.sq4),
        )
        self.lib.fa_engine_set_binary(self._handle, _ptr(self.binary))
        self.lib.fa_engine_set_sq4(
            self._handle, _ptr(self.sq4), _ptr(self.vmin), _ptr(self.scale)
        )
        self.sidecar_build_cpu_s = time.process_time() - sidecar_c0
        self.sidecar_build_wall_s = time.perf_counter() - sidecar_t0
        self._out_ids = np.empty(1024, dtype=np.int32)
        self._out_dists = np.empty(1024, dtype=np.float64)
        self._evals = np.zeros(1, dtype=np.int64)
        self._hops = np.zeros(1, dtype=np.int32)
        self._graph_evals = np.zeros(1, dtype=np.int32)
        self._budget_abort = np.zeros(1, dtype=np.int32)
        self._cutover = np.zeros(1, dtype=np.int32)
        self.build_wall_s = 0.0
        self.build_cpu_s = 0.0
        if build_graph:
            self.build(ef_construction=ef_construction, seed=seed)

    def close(self) -> None:
        if getattr(self, "_handle", None):
            self.lib.fa_engine_free(self._handle)
            self._handle = None

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def graph_nbytes(self) -> int:
        return int(
            self.neigh0.nbytes
            + self.deg0.nbytes
            + self.neigh_u.nbytes
            + self.deg_u.nbytes
            + self.levels.nbytes
        )

    def binary_nbytes(self) -> int:
        return int(self.binary.nbytes)

    def sq4_nbytes(self) -> int:
        return int(self.sq4.nbytes + self.vmin.nbytes + self.scale.nbytes)

    def sq4_fastscan_nbytes(self) -> int:
        return int(self.sq4_fs_nbytes + self.vmin.nbytes + self.scale.nbytes)

    def build(self, ef_construction: int = 200, seed: int = 0) -> None:
        rng = np.random.default_rng(seed)
        ml = 1.0 / np.log(max(self.m, 2))
        order = rng.permutation(self.n).astype(np.int32)
        levels = np.empty(self.n, dtype=np.int32)
        for i in range(self.n):
            lvl = int(np.floor(-np.log(max(rng.random(), 1e-12)) * ml))
            levels[i] = min(lvl, self.max_level_cap - 1)
        self.levels[:] = levels
        t0 = time.perf_counter()
        c0 = time.process_time()
        rc = self.lib.fa_hnsw_build(
            self._handle, _ptr(order), _ptr(self.levels), int(ef_construction)
        )
        self.build_cpu_s = time.process_time() - c0
        self.build_wall_s = time.perf_counter() - t0
        if rc != 0:
            raise RuntimeError(f"fa_hnsw_build failed rc={rc}")
        self.entry_point = int(self.lib.fa_engine_entry(self._handle))
        self.max_level = int(self.lib.fa_engine_max_level(self._handle))
        self.lib.fa_engine_set_graph(
            self._handle,
            _ptr(self.neigh0),
            _ptr(self.deg0),
            _ptr(self.neigh_u),
            _ptr(self.deg_u),
            _ptr(self.levels),
            int(self.entry_point),
            int(self.max_level),
        )

    def _query(self, query: np.ndarray) -> np.ndarray:
        return np.ascontiguousarray(query, dtype=np.float32)

    def exact_scan(self, query: np.ndarray, ids: np.ndarray, k: int = 10):
        q = self._query(query)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        n_found = self.lib.fa_exact_scan(
            self._handle,
            _ptr(q),
            _ptr(id_arr),
            int(id_arr.size),
            int(k),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
        )

    def upfront_binary(self, query: np.ndarray, ids: np.ndarray, k: int = 10, rerank_k: int = 4000):
        q = self._query(query)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        n_found = self.lib.fa_upfront_binary(
            self._handle,
            _ptr(q),
            _ptr(id_arr),
            int(id_arr.size),
            int(k),
            int(rerank_k),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
        )

    def upfront_sq4(self, query: np.ndarray, ids: np.ndarray, k: int = 10, rerank_k: int = 4000):
        q = self._query(query)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        n_found = self.lib.fa_upfront_sq4(
            self._handle,
            _ptr(q),
            _ptr(id_arr),
            int(id_arr.size),
            int(k),
            int(rerank_k),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
        )

    def upfront_sq4_fastscan(
        self, query: np.ndarray, ids: np.ndarray, k: int = 10, rerank_k: int = 4000
    ):
        q = self._query(query)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        n_found = self.lib.fa_upfront_sq4_fastscan(
            self._handle,
            _ptr(q),
            _ptr(id_arr),
            int(id_arr.size),
            int(k),
            int(rerank_k),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
        )

    def sq4_scalar_scores(self, query: np.ndarray, ids: np.ndarray) -> np.ndarray:
        q = self._query(query)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        out = np.empty(id_arr.size, dtype=np.float32)
        self.lib.fa_sq4_scalar_scores(
            self._handle, _ptr(q), _ptr(id_arr), int(id_arr.size), _ptr(out)
        )
        return out

    def sq4_fastscan_scores(self, query: np.ndarray, ids: np.ndarray) -> np.ndarray:
        q = self._query(query)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        out = np.empty(id_arr.size, dtype=np.float32)
        self.lib.fa_sq4_fastscan_scores(
            self._handle, _ptr(q), _ptr(id_arr), int(id_arr.size), _ptr(out)
        )
        return out

    def fastscan_block_parity(self, query: np.ndarray, block: int) -> tuple[np.ndarray, np.ndarray]:
        q = self._query(query)
        active = np.zeros(32, dtype=np.uint32)
        scalar = np.zeros(32, dtype=np.uint32)
        rc = self.lib.fa_fastscan_block_parity(
            self._handle, _ptr(q), int(block), _ptr(active), _ptr(scalar)
        )
        if rc != 32:
            raise RuntimeError(f"fa_fastscan_block_parity failed rc={rc}")
        return active, scalar

    def unfiltered_search(self, query: np.ndarray, ef: int, k: int = 10):
        q = self._query(query)
        n_found = self.lib.fa_unfiltered_search(
            self._handle,
            _ptr(q),
            int(ef),
            int(k),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
            _ptr(self._hops),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
            int(self._hops[0]),
        )

    def bitset_search(self, query: np.ndarray, mask: np.ndarray, ef: int, k: int = 10):
        q = self._query(query)
        auth = np.ascontiguousarray(mask, dtype=np.uint8)
        n_found = self.lib.fa_bitset_search(
            self._handle,
            _ptr(q),
            _ptr(auth),
            int(ef),
            int(k),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
            _ptr(self._hops),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
            int(self._hops[0]),
        )

    def budget_search(
        self,
        query: np.ndarray,
        mask: np.ndarray,
        ids: np.ndarray,
        *,
        ef: int,
        k: int,
        dist_budget: int,
        rerank_k: int,
        cutover_kind: int,
    ):
        q = self._query(query)
        auth = np.ascontiguousarray(mask, dtype=np.uint8)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        n_found = self.lib.fa_budget_search(
            self._handle,
            _ptr(q),
            _ptr(auth),
            _ptr(id_arr),
            int(id_arr.size),
            int(ef),
            int(k),
            int(dist_budget),
            int(rerank_k),
            int(cutover_kind),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
            _ptr(self._hops),
            _ptr(self._graph_evals),
            _ptr(self._budget_abort),
            _ptr(self._cutover),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
            int(self._hops[0]),
            int(self._graph_evals[0]),
            bool(self._budget_abort[0]),
            int(self._cutover[0]),
        )


class C99IvfEngine:
    """Compiled MaskSwitched-IVF index over cluster-reordered SQ4 codes."""

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        k_clusters: int | None = None,
        seed: int = 0,
        n_iter: int = 6,
        sample_n: int | None = None,
    ) -> None:
        self.lib = load_c99_library()
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.n = int(self.vectors.shape[0])
        self.dim = int(self.vectors.shape[1])
        default_k = int(self.lib.fa_ivf_default_k(self.n))
        self.k_clusters = int(k_clusters if k_clusters is not None else default_k)
        self.k_clusters = int(min(max(self.k_clusters, 1), self.n))
        if sample_n is None:
            sample_n = int(min(self.n, max(self.k_clusters * 32, 8192)))
        self.sample_n = int(sample_n)
        self.n_iter = int(n_iter)
        self.seed = int(seed)
        self._handle = self.lib.fa_ivf_create(self.n, self.dim, self.k_clusters)
        if not self._handle:
            raise RuntimeError("fa_ivf_create failed")
        self.lib.fa_ivf_set_vectors(self._handle, _ptr(self.vectors))
        t0 = time.perf_counter()
        c0 = time.process_time()
        rc = self.lib.fa_ivf_build(
            self._handle, _ptr(self.vectors), self.seed, self.n_iter, self.sample_n
        )
        self.build_cpu_s = time.process_time() - c0
        self.build_wall_s = time.perf_counter() - t0
        if rc != 0:
            raise RuntimeError(f"fa_ivf_build failed rc={rc}")
        self._out_ids = np.empty(1024, dtype=np.int32)
        self._out_dists = np.empty(1024, dtype=np.float64)
        self._evals = np.zeros(1, dtype=np.int64)
        self.offsets = np.empty(self.k_clusters + 1, dtype=np.int32)
        self.reorder_ids = np.empty(self.n, dtype=np.int32)
        self.lib.fa_ivf_copy_offsets(self._handle, _ptr(self.offsets))
        self.lib.fa_ivf_copy_reorder(self._handle, _ptr(self.reorder_ids))
        self.centroids = np.empty((self.k_clusters, self.dim), dtype=np.float32)
        self.sq4 = np.empty((self.n, (self.dim + 1) // 2), dtype=np.uint8)
        self.lib.fa_ivf_copy_centroids(self._handle, _ptr(self.centroids))
        self.lib.fa_ivf_copy_sq4(self._handle, _ptr(self.sq4))
        fs_nbytes = int(self.lib.fa_ivf_fs_nbytes(self._handle))
        self.sq4_fs = np.empty(max(fs_nbytes, 1), dtype=np.uint8)
        if fs_nbytes > 0:
            self.lib.fa_ivf_copy_fs(self._handle, _ptr(self.sq4_fs))
        else:
            self.sq4_fs = np.empty(0, dtype=np.uint8)

    def close(self) -> None:
        if getattr(self, "_handle", None):
            self.lib.fa_ivf_free(self._handle)
            self._handle = None

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def index_nbytes(self) -> int:
        return int(self.lib.fa_ivf_index_nbytes(self._handle))

    def cluster_popcount(self, mask: np.ndarray, cluster: int) -> int:
        auth = np.ascontiguousarray(mask, dtype=np.uint8)
        return int(self.lib.fa_ivf_cluster_popcount(self._handle, _ptr(auth), int(cluster)))

    def last_stats(self) -> dict[str, int]:
        return {
            "nprobe": int(self.lib.fa_ivf_last_nprobe(self._handle)),
            "survivors": int(self.lib.fa_ivf_last_survivors(self._handle)),
            "fastscan_clusters": int(self.lib.fa_ivf_last_fastscan_clusters(self._handle)),
            "sparse_clusters": int(self.lib.fa_ivf_last_sparse_clusters(self._handle)),
            "empty_skips": int(self.lib.fa_ivf_last_empty_skips(self._handle)),
        }

    def search(
        self,
        query: np.ndarray,
        ids: np.ndarray,
        *,
        k: int = 10,
        rerank_k: int = 4000,
        yield_budget: int = 4000,
        nprobe: int = 0,
        theta: float = 0.125,
        kernel_mode: int = 0,
    ):
        q = np.ascontiguousarray(query, dtype=np.float32)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        n_found = self.lib.fa_ivf_search(
            self._handle,
            _ptr(q),
            _ptr(id_arr),
            int(id_arr.size),
            int(k),
            int(rerank_k),
            int(yield_budget),
            int(nprobe),
            float(theta),
            int(kernel_mode),
            _ptr(self._out_ids),
            _ptr(self._out_dists),
            _ptr(self._evals),
        )
        return (
            self._out_ids[:n_found].copy(),
            self._out_dists[:n_found].copy(),
            int(self._evals[0]),
            self.last_stats(),
        )

    def score_cluster_kernels(self, query: np.ndarray, ids: np.ndarray, cluster: int):
        q = np.ascontiguousarray(query, dtype=np.float32)
        id_arr = np.ascontiguousarray(ids, dtype=np.int32)
        cap = max(int(id_arr.size), 1)
        out_ids = np.empty(cap, dtype=np.int32)
        sparse = np.empty(cap, dtype=np.float32)
        dense = np.empty(cap, dtype=np.float32)
        n_keep = self.lib.fa_ivf_score_cluster_kernels(
            self._handle,
            _ptr(q),
            _ptr(id_arr),
            int(id_arr.size),
            int(cluster),
            _ptr(sparse),
            _ptr(dense),
            _ptr(out_ids),
            cap,
        )
        if n_keep < 0:
            raise RuntimeError(f"fa_ivf_score_cluster_kernels failed rc={n_keep}")
        return out_ids[:n_keep].copy(), sparse[:n_keep].copy(), dense[:n_keep].copy()
