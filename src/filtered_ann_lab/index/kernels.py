"""Numba-compiled HNSW graph kernel and shared L2 distance evaluations.

Every graph baseline, RACORN-1, and CostBoundedAdaptiveHNSW call into this
module so hop counts and distance-evaluation counters are comparable.
Unvisited neighbor lists are scored as a single batched L2 slice.
"""

from __future__ import annotations

import numpy as np
from numba import njit

# Search modes
MODE_UNFILTERED = 0
MODE_BITSET = 1
MODE_ACORN = 2
MODE_SEEDED = 3
MODE_RACORN = 4

BATCH_CAP = 2048


def batch_l2sq(vectors: np.ndarray, ids: np.ndarray, query: np.ndarray) -> np.ndarray:
    """Vectorized L2 squared distances for a neighbor-id slice (NumPy)."""
    ids_arr = np.asarray(ids, dtype=np.int32)
    if ids_arr.size == 0:
        return np.empty(0, dtype=np.float64)
    sub = vectors[ids_arr]
    diff = sub - np.asarray(query, dtype=np.float32)
    return np.einsum("ij,ij->i", diff, diff)


@njit(cache=True, fastmath=True)
def l2sq_row(vectors: np.ndarray, i: int, query: np.ndarray) -> float:
    acc = 0.0
    dim = query.shape[0]
    for d in range(dim):
        diff = vectors[i, d] - query[d]
        acc += diff * diff
    return acc


@njit(cache=True, fastmath=True)
def l2sq_pair(vectors: np.ndarray, i: int, j: int) -> float:
    acc = 0.0
    dim = vectors.shape[1]
    for d in range(dim):
        diff = vectors[i, d] - vectors[j, d]
        acc += diff * diff
    return acc


@njit(cache=True, fastmath=True)
def l2sq_batch_ids(
    vectors: np.ndarray,
    query: np.ndarray,
    ids: np.ndarray,
    n_ids: int,
    out_d: np.ndarray,
) -> None:
    """Score a contiguous neighbor-id slice against one query."""
    for t in range(n_ids):
        out_d[t] = l2sq_row(vectors, int(ids[t]), query)


@njit(cache=True)
def _min_sift_up(hd: np.ndarray, hi: np.ndarray, i: int) -> None:
    while i > 0:
        p = (i - 1) // 2
        if hd[p] < hd[i] or (hd[p] == hd[i] and hi[p] <= hi[i]):
            break
        hd[p], hd[i] = hd[i], hd[p]
        hi[p], hi[i] = hi[i], hi[p]
        i = p


@njit(cache=True)
def _min_sift_down(hd: np.ndarray, hi: np.ndarray, size: int, i: int) -> None:
    while True:
        left = 2 * i + 1
        r = left + 1
        best = i
        if left < size and (hd[left] < hd[best] or (hd[left] == hd[best] and hi[left] < hi[best])):
            best = left
        if r < size and (hd[r] < hd[best] or (hd[r] == hd[best] and hi[r] < hi[best])):
            best = r
        if best == i:
            break
        hd[best], hd[i] = hd[i], hd[best]
        hi[best], hi[i] = hi[i], hi[best]
        i = best


@njit(cache=True)
def minheap_push(hd: np.ndarray, hi: np.ndarray, size: int, dist: float, idx: int) -> int:
    hd[size] = dist
    hi[size] = idx
    _min_sift_up(hd, hi, size)
    return size + 1


@njit(cache=True)
def minheap_pop(hd: np.ndarray, hi: np.ndarray, size: int) -> tuple[int, float, int]:
    dist = hd[0]
    idx = hi[0]
    size -= 1
    if size > 0:
        hd[0] = hd[size]
        hi[0] = hi[size]
        _min_sift_down(hd, hi, size, 0)
    return size, dist, idx


@njit(cache=True)
def _max_sift_up(hd: np.ndarray, hi: np.ndarray, i: int) -> None:
    while i > 0:
        p = (i - 1) // 2
        if hd[p] > hd[i] or (hd[p] == hd[i] and hi[p] <= hi[i]):
            break
        hd[p], hd[i] = hd[i], hd[p]
        hi[p], hi[i] = hi[i], hi[p]
        i = p


@njit(cache=True)
def _max_sift_down(hd: np.ndarray, hi: np.ndarray, size: int, i: int) -> None:
    while True:
        left = 2 * i + 1
        r = left + 1
        best = i
        if left < size and (hd[left] > hd[best] or (hd[left] == hd[best] and hi[left] > hi[best])):
            best = left
        if r < size and (hd[r] > hd[best] or (hd[r] == hd[best] and hi[r] > hi[best])):
            best = r
        if best == i:
            break
        hd[best], hd[i] = hd[i], hd[best]
        hi[best], hi[i] = hi[i], hi[best]
        i = best


@njit(cache=True)
def maxheap_push(hd: np.ndarray, hi: np.ndarray, size: int, dist: float, idx: int) -> int:
    hd[size] = dist
    hi[size] = idx
    _max_sift_up(hd, hi, size)
    return size + 1


@njit(cache=True)
def maxheap_pop(hd: np.ndarray, hi: np.ndarray, size: int) -> tuple[int, float, int]:
    dist = hd[0]
    idx = hi[0]
    size -= 1
    if size > 0:
        hd[0] = hd[size]
        hi[0] = hi[size]
        _max_sift_down(hd, hi, size, 0)
    return size, dist, idx


@njit(cache=True)
def _layer_neighbors(
    node: int,
    layer: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
) -> tuple[np.ndarray, int]:
    if layer == 0:
        return neigh0[node], int(deg0[node])
    return neigh_u[layer - 1, node], int(deg_u[layer - 1, node])


@njit(cache=True)
def _collect_unvisited(
    neigh: np.ndarray,
    deg: int,
    visited: np.ndarray,
    visit_gen: int,
    batch_ids: np.ndarray,
) -> int:
    n_batch = 0
    for j in range(deg):
        nb = int(neigh[j])
        if nb < 0 or visited[nb] == visit_gen:
            continue
        visited[nb] = visit_gen
        if n_batch < batch_ids.shape[0]:
            batch_ids[n_batch] = nb
            n_batch += 1
    return n_batch


@njit(cache=True, fastmath=True)
def greedy_closest(
    vectors: np.ndarray,
    query: np.ndarray,
    entry: int,
    layer: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    dist_evals: np.ndarray,
    dist_budget: int,
    budget_abort: np.ndarray,
) -> tuple[int, float]:
    """Greedy ef=1 descent on an upper layer. Returns (node, dist)."""
    cur = entry
    if dist_budget > 0 and dist_evals[0] >= dist_budget:
        budget_abort[0] = 1
        return cur, 1.0e30
    cur_d = l2sq_row(vectors, cur, query)
    dist_evals[0] += 1
    improved = True
    hops = 0
    batch_ids = np.empty(BATCH_CAP, dtype=np.int32)
    batch_d = np.empty(BATCH_CAP, dtype=np.float64)
    while improved and hops < 64:
        if dist_budget > 0 and dist_evals[0] >= dist_budget:
            budget_abort[0] = 1
            break
        improved = False
        hops += 1
        neigh, deg = _layer_neighbors(cur, layer, neigh0, deg0, neigh_u, deg_u)
        n_batch = 0
        for j in range(deg):
            nb = int(neigh[j])
            if nb < 0:
                continue
            if n_batch < BATCH_CAP:
                batch_ids[n_batch] = nb
                n_batch += 1
        if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
            n_batch = dist_budget - dist_evals[0]
            if n_batch < 0:
                n_batch = 0
            budget_abort[0] = 1
        if n_batch > 0:
            l2sq_batch_ids(vectors, query, batch_ids, n_batch, batch_d)
            dist_evals[0] += n_batch
            for t in range(n_batch):
                d = batch_d[t]
                if d < cur_d:
                    cur_d = d
                    cur = int(batch_ids[t])
                    improved = True
        if budget_abort[0] != 0:
            break
    return cur, cur_d


@njit(cache=True, fastmath=True)
def search_layer(
    vectors: np.ndarray,
    query: np.ndarray,
    entries: np.ndarray,
    n_entries: int,
    ef: int,
    layer: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    visited: np.ndarray,
    visit_gen: int,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
) -> int:
    """Unfiltered HNSW beam search on one layer. Returns result-heap size."""
    cand_size = 0
    res_size = 0
    hops = 0
    batch_ids = np.empty(BATCH_CAP, dtype=np.int32)
    batch_d = np.empty(BATCH_CAP, dtype=np.float64)
    for e in range(n_entries):
        ep = int(entries[e])
        if ep < 0 or visited[ep] == visit_gen:
            continue
        visited[ep] = visit_gen
        d = l2sq_row(vectors, ep, query)
        dist_evals[0] += 1
        cand_size = minheap_push(cand_d, cand_i, cand_size, d, ep)
        res_size = maxheap_push(res_d, res_i, res_size, d, ep)

    while cand_size > 0:
        cand_size, c_dist, c = minheap_pop(cand_d, cand_i, cand_size)
        worst = res_d[0] if res_size > 0 else 1.0e30
        if c_dist > worst and res_size >= ef:
            break
        hops += 1
        neigh, deg = _layer_neighbors(c, layer, neigh0, deg0, neigh_u, deg_u)
        n_batch = _collect_unvisited(neigh, deg, visited, visit_gen, batch_ids)
        l2sq_batch_ids(vectors, query, batch_ids, n_batch, batch_d)
        dist_evals[0] += n_batch
        for t in range(n_batch):
            nb = int(batch_ids[t])
            d = batch_d[t]
            worst = res_d[0] if res_size > 0 else 1.0e30
            if d < worst or res_size < ef:
                if cand_size < cand_d.shape[0] - 1:
                    cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                if res_size < ef:
                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                else:
                    res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
    hops_out[0] += hops
    return res_size


@njit(cache=True, fastmath=True)
def select_neighbors_heuristic(
    vectors: np.ndarray,
    node: int,
    cand_ids: np.ndarray,
    cand_dists: np.ndarray,
    n_cand: int,
    m: int,
    out_ids: np.ndarray,
) -> int:
    """HNSW neighbor heuristic: prefer diverse directions, then fill by proximity."""
    order = np.empty(n_cand, dtype=np.int32)
    for i in range(n_cand):
        order[i] = i
    for i in range(1, n_cand):
        key = order[i]
        j = i - 1
        while j >= 0 and cand_dists[order[j]] > cand_dists[key]:
            order[j + 1] = order[j]
            j -= 1
        order[j + 1] = key

    selected = 0
    taken = np.zeros(n_cand, dtype=np.uint8)
    for oi in range(n_cand):
        if selected >= m:
            break
        ci = int(order[oi])
        cid = int(cand_ids[ci])
        if cid == node or cid < 0:
            continue
        good = True
        for s in range(selected):
            sid = int(out_ids[s])
            if l2sq_pair(vectors, cid, sid) < cand_dists[ci]:
                good = False
                break
        if good:
            out_ids[selected] = cid
            taken[ci] = 1
            selected += 1

    if selected < m:
        for oi in range(n_cand):
            if selected >= m:
                break
            ci = int(order[oi])
            if taken[ci] == 1:
                continue
            cid = int(cand_ids[ci])
            if cid == node or cid < 0:
                continue
            dup = False
            for s in range(selected):
                if out_ids[s] == cid:
                    dup = True
                    break
            if dup:
                continue
            out_ids[selected] = cid
            selected += 1
    return selected


@njit(cache=True)
def _set_neighbors(
    node: int,
    layer: int,
    ids: np.ndarray,
    n_ids: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
) -> None:
    if layer == 0:
        deg0[node] = n_ids
        for i in range(neigh0.shape[1]):
            neigh0[node, i] = ids[i] if i < n_ids else -1
    else:
        deg_u[layer - 1, node] = n_ids
        for i in range(neigh_u.shape[2]):
            neigh_u[layer - 1, node, i] = ids[i] if i < n_ids else -1


@njit(cache=True, fastmath=True)
def _add_or_prune_reverse(
    vectors: np.ndarray,
    src: int,
    dst: int,
    layer: int,
    m_max: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    scratch_ids: np.ndarray,
    scratch_d: np.ndarray,
    selected: np.ndarray,
) -> None:
    neigh, deg = _layer_neighbors(dst, layer, neigh0, deg0, neigh_u, deg_u)
    for i in range(deg):
        if int(neigh[i]) == src:
            return
    if deg < m_max:
        if layer == 0:
            neigh0[dst, deg] = src
            deg0[dst] = deg + 1
        else:
            neigh_u[layer - 1, dst, deg] = src
            deg_u[layer - 1, dst] = deg + 1
        return
    n_cand = 0
    pair_ids = np.empty(deg + 1, dtype=np.int32)
    for i in range(deg):
        nb = int(neigh[i])
        if nb < 0:
            continue
        pair_ids[n_cand] = nb
        n_cand += 1
    pair_ids[n_cand] = src
    n_cand += 1
    # Batch pairwise L2 from dst to current neighbors plus the reverse candidate.
    query = vectors[dst]
    l2sq_batch_ids(vectors, query, pair_ids, n_cand, scratch_d)
    for i in range(n_cand):
        scratch_ids[i] = pair_ids[i]
    n_sel = select_neighbors_heuristic(vectors, dst, scratch_ids, scratch_d, n_cand, m_max, selected)
    _set_neighbors(dst, layer, selected, n_sel, neigh0, deg0, neigh_u, deg_u)


@njit(cache=True, fastmath=True)
def insert_node(
    vectors: np.ndarray,
    node: int,
    level: int,
    max_level: int,
    entry: int,
    m: int,
    m_max0: int,
    ef_construction: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    visited: np.ndarray,
    visit_gen_box: np.ndarray,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
    scratch_ids: np.ndarray,
    scratch_d: np.ndarray,
    selected: np.ndarray,
    entries_buf: np.ndarray,
) -> tuple[int, int]:
    """Insert `node` into the graph. Returns (new_entry, new_max_level)."""
    query = vectors[node]
    if entry < 0:
        return node, level

    cur = entry
    for layer in range(max_level, level, -1):
        dummy_abort = np.zeros(1, dtype=np.int32)
        cur, _ = greedy_closest(
            vectors, query, cur, layer, neigh0, deg0, neigh_u, deg_u, dist_evals, 0, dummy_abort
        )

    top = level if level < max_level else max_level
    for layer in range(top, -1, -1):
        visit_gen_box[0] += 1
        if visit_gen_box[0] >= 2_000_000_000:
            visited[:] = 0
            visit_gen_box[0] = 1
        entries_buf[0] = cur
        res_size = search_layer(
            vectors,
            query,
            entries_buf,
            1,
            ef_construction,
            layer,
            neigh0,
            deg0,
            neigh_u,
            deg_u,
            visited,
            visit_gen_box[0],
            cand_d,
            cand_i,
            res_d,
            res_i,
            dist_evals,
            hops_out,
        )
        n_cand = 0
        for i in range(res_size):
            cid = int(res_i[i])
            if cid == node:
                continue
            scratch_ids[n_cand] = cid
            scratch_d[n_cand] = res_d[i]
            n_cand += 1
        m_layer = m_max0 if layer == 0 else m
        n_sel = select_neighbors_heuristic(
            vectors, node, scratch_ids, scratch_d, n_cand, m_layer, selected
        )
        _set_neighbors(node, layer, selected, n_sel, neigh0, deg0, neigh_u, deg_u)
        m_max = m_max0 if layer == 0 else m
        for i in range(n_sel):
            _add_or_prune_reverse(
                vectors,
                node,
                int(selected[i]),
                layer,
                m_max,
                neigh0,
                deg0,
                neigh_u,
                deg_u,
                scratch_ids,
                scratch_d,
                selected,
            )
        best_d = 1.0e30
        best_i = cur
        for i in range(res_size):
            if res_d[i] < best_d:
                best_d = res_d[i]
                best_i = int(res_i[i])
        cur = best_i

    if level > max_level:
        return node, level
    return entry, max_level


@njit(cache=True)
def _extract_sorted(
    res_size: int,
    res_i: np.ndarray,
    res_d: np.ndarray,
    out_ids: np.ndarray,
    out_dists: np.ndarray,
) -> int:
    n = res_size
    for i in range(n):
        out_ids[i] = res_i[i]
        out_dists[i] = res_d[i]
    for i in range(1, n):
        kid = out_ids[i]
        kd = out_dists[i]
        j = i - 1
        while j >= 0 and out_dists[j] > kd:
            out_ids[j + 1] = out_ids[j]
            out_dists[j + 1] = out_dists[j]
            j -= 1
        out_ids[j + 1] = kid
        out_dists[j + 1] = kd
    return n


@njit(cache=True, fastmath=True)
def knn_search_unfiltered(
    vectors: np.ndarray,
    query: np.ndarray,
    entry: int,
    max_level: int,
    ef: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    visited: np.ndarray,
    visit_gen_box: np.ndarray,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
    entries_buf: np.ndarray,
    out_ids: np.ndarray,
    out_dists: np.ndarray,
) -> int:
    dist_evals[0] = 0
    hops_out[0] = 0
    if entry < 0:
        return 0
    cur = entry
    for layer in range(max_level, 0, -1):
        dummy_abort = np.zeros(1, dtype=np.int32)
        cur, _ = greedy_closest(
            vectors, query, cur, layer, neigh0, deg0, neigh_u, deg_u, dist_evals, 0, dummy_abort
        )
    visit_gen_box[0] += 1
    if visit_gen_box[0] >= 2_000_000_000:
        visited[:] = 0
        visit_gen_box[0] = 1
    entries_buf[0] = cur
    res_size = search_layer(
        vectors,
        query,
        entries_buf,
        1,
        ef,
        0,
        neigh0,
        deg0,
        neigh_u,
        deg_u,
        visited,
        visit_gen_box[0],
        cand_d,
        cand_i,
        res_d,
        res_i,
        dist_evals,
        hops_out,
    )
    return _extract_sorted(res_size, res_i, res_d, out_ids, out_dists)


@njit(cache=True)
def _budget_hit(dist_evals: np.ndarray, dist_budget: int, budget_abort: np.ndarray) -> bool:
    if dist_budget > 0 and dist_evals[0] >= dist_budget:
        budget_abort[0] = 1
        return True
    return False


@njit(cache=True, fastmath=True)
def _consider_filtered(
    vectors: np.ndarray,
    query: np.ndarray,
    nb: int,
    authorized: np.ndarray,
    visited: np.ndarray,
    visit_gen: int,
    ef: int,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    cand_size: int,
    res_d: np.ndarray,
    res_i: np.ndarray,
    res_size: int,
    dist_evals: np.ndarray,
    allow_unauthorized_nav: bool,
    dist_budget: int,
    budget_abort: np.ndarray,
    as_bridge: bool,
) -> tuple[int, int]:
    if nb < 0 or visited[nb] == visit_gen:
        return cand_size, res_size
    visited[nb] = visit_gen
    is_auth = authorized[nb] != 0
    if (not is_auth) and (not allow_unauthorized_nav) and (not as_bridge):
        return cand_size, res_size
    if _budget_hit(dist_evals, dist_budget, budget_abort):
        return cand_size, res_size
    d = l2sq_row(vectors, nb, query)
    dist_evals[0] += 1
    worst = res_d[0] if res_size > 0 else 1.0e30
    if d < worst or res_size < ef:
        if cand_size < cand_d.shape[0] - 1:
            cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
        if is_auth and (not as_bridge):
            if res_size < ef:
                res_size = maxheap_push(res_d, res_i, res_size, d, nb)
            elif d < res_d[0]:
                res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                res_size = maxheap_push(res_d, res_i, res_size, d, nb)
    if _budget_hit(dist_evals, dist_budget, budget_abort):
        return cand_size, res_size
    return cand_size, res_size


@njit(cache=True)
def _stride_indices(n_pool: int, n_take: int, out_idx: np.ndarray) -> int:
    """Keep every floor(n_pool / n_take)-th entry so samples span the pool."""
    if n_take <= 0 or n_pool <= 0:
        return 0
    if n_take >= n_pool:
        for i in range(n_pool):
            out_idx[i] = i
        return n_pool
    stride = n_pool // n_take
    if stride < 1:
        stride = 1
    taken = 0
    i = 0
    while taken < n_take and i < n_pool:
        out_idx[taken] = i
        taken += 1
        i += stride
    # Fill any shortfall from the tail so the budget is met when possible.
    i = n_pool - 1
    while taken < n_take and i >= 0:
        dup = False
        for t in range(taken):
            if out_idx[t] == i:
                dup = True
                break
        if not dup:
            out_idx[taken] = i
            taken += 1
        i -= 1
    return taken


@njit(cache=True)
def _sprt_observe(
    authorized: np.ndarray,
    nb: int,
    sprt_enable: bool,
    sprt_decided: bool,
    obs: int,
    llr: float,
    sprt_w: int,
    sprt_ll_one: float,
    sprt_ll_zero: float,
    sprt_llr_high: float,
    sprt_llr_low: float,
    pass_obs: np.ndarray,
    sprt_abort: np.ndarray,
    trigger_mode: int,
    naive_w: int,
    naive_thresh: float,
    naive_ring: np.ndarray,
    naive_meta: np.ndarray,
) -> tuple[bool, int, float, bool]:
    """Returns (sprt_decided, obs, llr, abort_now).

    trigger_mode: 0 keeps Wald when sprt_enable (legacy), 1 = WaldSPRT, 2 = NaiveWindow.
    naive_meta: [filled, ring_idx, window_passes, total_obs].
    """
    if (not sprt_enable) or sprt_decided or nb < 0:
        return sprt_decided, obs, llr, False
    mode = trigger_mode if trigger_mode != 0 else 1
    if mode == 2:
        bit = 1 if authorized[nb] != 0 else 0
        filled = int(naive_meta[0])
        idx = int(naive_meta[1])
        passes = int(naive_meta[2])
        w = naive_w if naive_w > 0 else 30
        if w > naive_ring.shape[0]:
            w = naive_ring.shape[0]
        if filled < w:
            naive_ring[filled] = bit
            filled += 1
            passes += bit
            naive_meta[0] = filled
            naive_meta[2] = passes
        else:
            old = int(naive_ring[idx])
            naive_ring[idx] = bit
            idx += 1
            if idx >= w:
                idx = 0
            passes = passes + bit - old
            naive_meta[1] = idx
            naive_meta[2] = passes
        naive_meta[3] += 1
        obs += 1
        if bit != 0:
            pass_obs[0] += 1
        pass_obs[1] += 1
        if filled >= w:
            rate = passes / float(w)
            if rate < naive_thresh:
                sprt_abort[0] = 1
                return True, obs, llr, True
        return False, obs, llr, False
    if obs >= sprt_w:
        return sprt_decided, obs, llr, False
    obs += 1
    if authorized[nb] != 0:
        llr += sprt_ll_one
        pass_obs[0] += 1
    else:
        llr += sprt_ll_zero
    pass_obs[1] += 1
    if llr >= sprt_llr_high:
        sprt_abort[0] = 1
        return True, obs, llr, True
    if llr <= sprt_llr_low:
        return True, obs, llr, False
    return False, obs, llr, False


@njit(cache=True, fastmath=True)
def search_layer_filtered(
    vectors: np.ndarray,
    query: np.ndarray,
    entries: np.ndarray,
    n_entries: int,
    ef: int,
    authorized: np.ndarray,
    mode: int,
    acorn_twohop_cap: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    visited: np.ndarray,
    visit_gen: int,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
    sprt_enable: bool,
    sprt_w: int,
    sprt_llr_low: float,
    sprt_llr_high: float,
    sprt_ll_one: float,
    sprt_ll_zero: float,
    sprt_p1: float,
    sprt_abort: np.ndarray,
    pass_obs: np.ndarray,
    bridge_neigh: np.ndarray,
    bridge_deg: np.ndarray,
    use_bridges: bool,
    dist_budget: int,
    budget_abort: np.ndarray,
    racorn_b: float,
    trigger_mode: int,
    naive_w: int,
    naive_thresh: float,
    naive_ring: np.ndarray,
    naive_meta: np.ndarray,
) -> int:
    """Layer-0 filtered beam search.

    mode BITSET: navigate through unauthorized nodes; only authorized enter results.
    mode ACORN: predicate subgraph; 2-hop expand when a 1-hop neighbor fails.
    mode SEEDED: like BITSET but starts from authorized seeds; optional SPRT + bridges.
    mode RACORN: ACORN-1 expansion plus stride-sampled transient bridges (ASF).
    """
    cand_size = 0
    res_size = 0
    hops = 0
    obs = 0
    llr = 0.0
    sprt_decided = False
    sprt_abort[0] = 0
    budget_abort[0] = 0
    naive_meta[0] = 0
    naive_meta[1] = 0
    naive_meta[2] = 0
    naive_meta[3] = 0
    allow_unauth = mode != MODE_ACORN and mode != MODE_RACORN
    batch_ids = np.empty(BATCH_CAP, dtype=np.int32)
    batch_d = np.empty(BATCH_CAP, dtype=np.float64)
    twohop_ids = np.empty(BATCH_CAP, dtype=np.int32)
    fail1 = np.empty(BATCH_CAP, dtype=np.int32)
    stride_idx = np.empty(BATCH_CAP, dtype=np.int32)

    for e in range(n_entries):
        ep = int(entries[e])
        if ep < 0 or visited[ep] == visit_gen:
            continue
        visited[ep] = visit_gen
        if _budget_hit(dist_evals, dist_budget, budget_abort):
            hops_out[0] += hops
            return res_size
        d = l2sq_row(vectors, ep, query)
        dist_evals[0] += 1
        cand_size = minheap_push(cand_d, cand_i, cand_size, d, ep)
        if authorized[ep] != 0:
            res_size = maxheap_push(res_d, res_i, res_size, d, ep)

    while cand_size > 0:
        if sprt_abort[0] != 0 or budget_abort[0] != 0:
            break
        cand_size, c_dist, c = minheap_pop(cand_d, cand_i, cand_size)
        worst = res_d[0] if res_size > 0 else 1.0e30
        if c_dist > worst and res_size >= ef:
            break
        hops += 1
        deg = int(deg0[c])

        if mode == MODE_RACORN:
            n_unvisited = 0
            n_c1 = 0
            n_f1 = 0
            n_batch = 0
            for j in range(deg):
                nb = int(neigh0[c, j])
                if nb < 0 or visited[nb] == visit_gen:
                    continue
                n_unvisited += 1
                sprt_decided, obs, llr, abort_now = _sprt_observe(
                    authorized,
                    nb,
                    sprt_enable,
                    sprt_decided,
                    obs,
                    llr,
                    sprt_w,
                    sprt_ll_one,
                    sprt_ll_zero,
                    sprt_llr_high,
                    sprt_llr_low,
                    pass_obs,
                    sprt_abort,
                    trigger_mode,
                    naive_w,
                    naive_thresh,
                    naive_ring,
                    naive_meta,
                )
                if abort_now:
                    hops_out[0] += hops
                    return res_size
                visited[nb] = visit_gen
                if n_batch < BATCH_CAP:
                    batch_ids[n_batch] = nb
                    n_batch += 1
                if authorized[nb] != 0:
                    n_c1 += 1
                elif n_f1 < BATCH_CAP:
                    fail1[n_f1] = nb
                    n_f1 += 1
            # Score the 1-hop slice once. Passing nodes enter W; failing nodes
            # stay on C as navigation candidates (transient bridges).
            if n_batch > 0:
                if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
                    remain = dist_budget - dist_evals[0]
                    if remain < 0:
                        remain = 0
                    n_batch = remain
                    budget_abort[0] = 1
                if n_batch > 0:
                    l2sq_batch_ids(vectors, query, batch_ids, n_batch, batch_d)
                    dist_evals[0] += n_batch
                    for t in range(n_batch):
                        nb = int(batch_ids[t])
                        d = batch_d[t]
                        is_auth = authorized[nb] != 0
                        worst = res_d[0] if res_size > 0 else 1.0e30
                        if d < worst or res_size < ef:
                            if cand_size < cand_d.shape[0] - 1:
                                cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                            if is_auth:
                                if res_size < ef:
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                elif d < res_d[0]:
                                    res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
            tau = int(racorn_b * n_unvisited)
            if tau < 0:
                tau = 0
            # Stride-sample 2-hop neighbors only when 1-hop passing supply is thin.
            if n_c1 < tau and res_size < ef and budget_abort[0] == 0:
                raw2 = 0
                for t in range(n_f1):
                    src = int(fail1[t])
                    deg2 = int(deg0[src])
                    for u in range(deg2):
                        nb2 = int(neigh0[src, u])
                        if nb2 < 0 or visited[nb2] == visit_gen:
                            continue
                        if raw2 < BATCH_CAP:
                            twohop_ids[raw2] = nb2
                            raw2 += 1
                cap2 = acorn_twohop_cap if acorn_twohop_cap > 0 else 16
                n_take = _stride_indices(raw2, cap2 if raw2 > cap2 else raw2, stride_idx)
                n_score = 0
                for t in range(n_take):
                    nb2 = int(twohop_ids[int(stride_idx[t])])
                    sprt_decided, obs, llr, abort_now = _sprt_observe(
                        authorized,
                        nb2,
                        sprt_enable,
                        sprt_decided,
                        obs,
                        llr,
                        sprt_w,
                        sprt_ll_one,
                        sprt_ll_zero,
                        sprt_llr_high,
                        sprt_llr_low,
                        pass_obs,
                        sprt_abort,
                        trigger_mode,
                        naive_w,
                        naive_thresh,
                        naive_ring,
                        naive_meta,
                    )
                    if abort_now:
                        hops_out[0] += hops
                        return res_size
                    if visited[nb2] == visit_gen:
                        continue
                    visited[nb2] = visit_gen
                    batch_ids[n_score] = nb2
                    n_score += 1
                if n_score > 0:
                    if dist_budget > 0 and dist_evals[0] + n_score > dist_budget:
                        remain = dist_budget - dist_evals[0]
                        if remain < 0:
                            remain = 0
                        n_score = remain
                        budget_abort[0] = 1
                    if n_score > 0:
                        l2sq_batch_ids(vectors, query, batch_ids, n_score, batch_d)
                        dist_evals[0] += n_score
                        for t in range(n_score):
                            nb = int(batch_ids[t])
                            d = batch_d[t]
                            is_auth = authorized[nb] != 0
                            worst = res_d[0] if res_size > 0 else 1.0e30
                            if d < worst or res_size < ef:
                                if cand_size < cand_d.shape[0] - 1:
                                    cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                                if is_auth:
                                    if res_size < ef:
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                    elif d < res_d[0]:
                                        res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
            if use_bridges and budget_abort[0] == 0:
                bdeg = int(bridge_deg[c])
                n_batch = 0
                for j in range(bdeg):
                    nb = int(bridge_neigh[c, j])
                    if nb < 0 or visited[nb] == visit_gen:
                        continue
                    visited[nb] = visit_gen
                    batch_ids[n_batch] = nb
                    n_batch += 1
                if n_batch > 0:
                    if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
                        remain = dist_budget - dist_evals[0]
                        if remain < 0:
                            remain = 0
                        n_batch = remain
                        budget_abort[0] = 1
                    if n_batch > 0:
                        l2sq_batch_ids(vectors, query, batch_ids, n_batch, batch_d)
                        dist_evals[0] += n_batch
                        for t in range(n_batch):
                            nb = int(batch_ids[t])
                            d = batch_d[t]
                            is_auth = authorized[nb] != 0
                            worst = res_d[0] if res_size > 0 else 1.0e30
                            if d < worst or res_size < ef:
                                if cand_size < cand_d.shape[0] - 1:
                                    cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                                if is_auth:
                                    if res_size < ef:
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                    elif d < res_d[0]:
                                        res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
        else:
            twohop_used = 0
            n_batch = 0
            for j in range(deg):
                nb = int(neigh0[c, j])
                if nb < 0:
                    continue
                sprt_decided, obs, llr, abort_now = _sprt_observe(
                    authorized,
                    nb,
                    sprt_enable,
                    sprt_decided,
                    obs,
                    llr,
                    sprt_w,
                    sprt_ll_one,
                    sprt_ll_zero,
                    sprt_llr_high,
                    sprt_llr_low,
                    pass_obs,
                    sprt_abort,
                    trigger_mode,
                    naive_w,
                    naive_thresh,
                    naive_ring,
                    naive_meta,
                )
                if abort_now:
                    hops_out[0] += hops
                    return res_size
                if mode == MODE_ACORN:
                    if authorized[nb] != 0:
                        if visited[nb] != visit_gen and n_batch < BATCH_CAP:
                            visited[nb] = visit_gen
                            batch_ids[n_batch] = nb
                            n_batch += 1
                    elif twohop_used < acorn_twohop_cap:
                        twohop_used += 1
                        deg2 = int(deg0[nb])
                        for t in range(deg2):
                            nb2 = int(neigh0[nb, t])
                            if nb2 < 0 or authorized[nb2] == 0 or visited[nb2] == visit_gen:
                                continue
                            visited[nb2] = visit_gen
                            if n_batch < BATCH_CAP:
                                batch_ids[n_batch] = nb2
                                n_batch += 1
                else:
                    if visited[nb] == visit_gen:
                        continue
                    is_auth = authorized[nb] != 0
                    if (not is_auth) and (not allow_unauth):
                        visited[nb] = visit_gen
                        continue
                    visited[nb] = visit_gen
                    if n_batch < BATCH_CAP:
                        batch_ids[n_batch] = nb
                        n_batch += 1
            if n_batch > 0:
                if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
                    remain = dist_budget - dist_evals[0]
                    if remain < 0:
                        remain = 0
                    n_batch = remain
                    budget_abort[0] = 1
                if n_batch > 0:
                    l2sq_batch_ids(vectors, query, batch_ids, n_batch, batch_d)
                    dist_evals[0] += n_batch
                    for t in range(n_batch):
                        nb = int(batch_ids[t])
                        d = batch_d[t]
                        is_auth = authorized[nb] != 0
                        worst = res_d[0] if res_size > 0 else 1.0e30
                        if d < worst or res_size < ef:
                            if cand_size < cand_d.shape[0] - 1:
                                cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                            if is_auth:
                                if res_size < ef:
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                elif d < res_d[0]:
                                    res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
            if use_bridges and budget_abort[0] == 0:
                bdeg = int(bridge_deg[c])
                n_batch = 0
                for j in range(bdeg):
                    nb = int(bridge_neigh[c, j])
                    if nb < 0 or visited[nb] == visit_gen:
                        continue
                    visited[nb] = visit_gen
                    if n_batch < BATCH_CAP:
                        batch_ids[n_batch] = nb
                        n_batch += 1
                if n_batch > 0:
                    if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
                        remain = dist_budget - dist_evals[0]
                        if remain < 0:
                            remain = 0
                        n_batch = remain
                        budget_abort[0] = 1
                    if n_batch > 0:
                        l2sq_batch_ids(vectors, query, batch_ids, n_batch, batch_d)
                        dist_evals[0] += n_batch
                        for t in range(n_batch):
                            nb = int(batch_ids[t])
                            d = batch_d[t]
                            is_auth = authorized[nb] != 0
                            worst = res_d[0] if res_size > 0 else 1.0e30
                            if d < worst or res_size < ef:
                                if cand_size < cand_d.shape[0] - 1:
                                    cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                                if is_auth:
                                    if res_size < ef:
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                    elif d < res_d[0]:
                                        res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)

        if sprt_enable and trigger_mode != 2 and (not sprt_decided) and obs >= sprt_w:
            rate = pass_obs[0] / obs if obs > 0 else 0.0
            if rate <= sprt_p1:
                sprt_abort[0] = 1
                hops_out[0] += hops
                return res_size
            sprt_decided = True
        if budget_abort[0] != 0:
            break

    hops_out[0] += hops
    return res_size


@njit(cache=True, fastmath=True)
def knn_search_filtered(
    vectors: np.ndarray,
    query: np.ndarray,
    entry: int,
    max_level: int,
    ef: int,
    authorized: np.ndarray,
    mode: int,
    acorn_twohop_cap: int,
    seeds: np.ndarray,
    n_seeds: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    visited: np.ndarray,
    visit_gen_box: np.ndarray,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
    entries_buf: np.ndarray,
    out_ids: np.ndarray,
    out_dists: np.ndarray,
    sprt_enable: bool,
    sprt_w: int,
    sprt_llr_low: float,
    sprt_llr_high: float,
    sprt_ll_one: float,
    sprt_ll_zero: float,
    sprt_p1: float,
    sprt_abort: np.ndarray,
    pass_obs: np.ndarray,
    bridge_neigh: np.ndarray,
    bridge_deg: np.ndarray,
    use_bridges: bool,
    dist_budget: int,
    budget_abort: np.ndarray,
    racorn_b: float,
    trigger_mode: int,
    naive_w: int,
    naive_thresh: float,
    naive_ring: np.ndarray,
    naive_meta: np.ndarray,
) -> int:
    dist_evals[0] = 0
    hops_out[0] = 0
    sprt_abort[0] = 0
    budget_abort[0] = 0
    pass_obs[0] = 0
    pass_obs[1] = 0
    if entry < 0 and n_seeds <= 0:
        return 0

    n_ent = 0
    if mode == MODE_SEEDED and n_seeds > 0:
        for s in range(n_seeds):
            sid = int(seeds[s])
            if sid >= 0:
                entries_buf[n_ent] = sid
                n_ent += 1
    else:
        cur = entry
        for layer in range(max_level, 0, -1):
            if _budget_hit(dist_evals, dist_budget, budget_abort):
                return 0
            cur, _ = greedy_closest(
                vectors,
                query,
                cur,
                layer,
                neigh0,
                deg0,
                neigh_u,
                deg_u,
                dist_evals,
                dist_budget,
                budget_abort,
            )
            if budget_abort[0] != 0:
                return 0
        entries_buf[0] = cur
        n_ent = 1
        # Extra layer-0 seeds (teleportation) join the greedy entry.
        if n_seeds > 0:
            for s in range(n_seeds):
                sid = int(seeds[s])
                if sid < 0:
                    continue
                dup = False
                for e in range(n_ent):
                    if entries_buf[e] == sid:
                        dup = True
                        break
                if (not dup) and n_ent < entries_buf.shape[0]:
                    entries_buf[n_ent] = sid
                    n_ent += 1

    visit_gen_box[0] += 1
    if visit_gen_box[0] >= 2_000_000_000:
        visited[:] = 0
        visit_gen_box[0] = 1

    res_size = search_layer_filtered(
        vectors,
        query,
        entries_buf,
        n_ent,
        ef,
        authorized,
        mode,
        acorn_twohop_cap,
        neigh0,
        deg0,
        visited,
        visit_gen_box[0],
        cand_d,
        cand_i,
        res_d,
        res_i,
        dist_evals,
        hops_out,
        sprt_enable,
        sprt_w,
        sprt_llr_low,
        sprt_llr_high,
        sprt_ll_one,
        sprt_ll_zero,
        sprt_p1,
        sprt_abort,
        pass_obs,
        bridge_neigh,
        bridge_deg,
        use_bridges,
        dist_budget,
        budget_abort,
        racorn_b,
        trigger_mode,
        naive_w,
        naive_thresh,
        naive_ring,
        naive_meta,
    )
    return _extract_sorted(res_size, res_i, res_d, out_ids, out_dists)


@njit(cache=True)
def collect_pruned_twohop(
    neigh0: np.ndarray,
    deg0: np.ndarray,
    node: int,
    out_ids: np.ndarray,
    seen: np.ndarray,
    visit_gen: int,
) -> int:
    """Collect unique 2-hop IDs that are absent from the pruned 1-hop list."""
    seen[node] = visit_gen
    deg = int(deg0[node])
    for t in range(deg):
        nb = int(neigh0[node, t])
        if nb >= 0:
            seen[nb] = visit_gen
    n_out = 0
    for t in range(deg):
        nb = int(neigh0[node, t])
        if nb < 0:
            continue
        deg2 = int(deg0[nb])
        for u in range(deg2):
            cand = int(neigh0[nb, u])
            if cand < 0 or seen[cand] == visit_gen:
                continue
            seen[cand] = visit_gen
            if n_out < out_ids.shape[0]:
                out_ids[n_out] = cand
                n_out += 1
    return n_out


@njit(cache=True, fastmath=True)
def recover_closest_pruned(
    vectors: np.ndarray,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    node: int,
    recover: int,
    out_ids: np.ndarray,
    seen: np.ndarray,
    visit_gen: int,
    scratch_ids: np.ndarray,
    scratch_d: np.ndarray,
) -> int:
    n_pruned = collect_pruned_twohop(neigh0, deg0, node, scratch_ids, seen, visit_gen)
    if n_pruned <= 0 or recover <= 0:
        return 0
    query = vectors[node]
    for i in range(n_pruned):
        scratch_d[i] = l2sq_row(vectors, int(scratch_ids[i]), query)
    take = recover if recover < n_pruned else n_pruned
    # Partial selection: repeatedly pick the current closest unused candidate.
    used = np.zeros(n_pruned, dtype=np.uint8)
    n_out = 0
    for _ in range(take):
        best = -1
        best_d = 1.0e30
        for i in range(n_pruned):
            if used[i] == 1:
                continue
            if scratch_d[i] < best_d:
                best_d = scratch_d[i]
                best = i
        if best < 0:
            break
        used[best] = 1
        out_ids[n_out] = scratch_ids[best]
        n_out += 1
    return n_out


def empty_bridge_tables(n: int, m_bridge: int = 1) -> tuple[np.ndarray, np.ndarray]:
    neigh = np.full((n, max(m_bridge, 1)), -1, dtype=np.int32)
    deg = np.zeros(n, dtype=np.int32)
    return neigh, deg
