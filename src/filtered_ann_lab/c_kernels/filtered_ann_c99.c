/* Self-contained C99 filtered-ANN kernels.
 *
 * Compile:
 *   gcc -O3 -march=native -shared -fPIC -std=c99 -o libfiltered_ann_c99.so \
 *       filtered_ann_c99.c -lm
 * Portable fallback drops -march=native.
 *
 * No dependencies beyond libc/libm. All search methods share this library so
 * ExactSIMD, 1-bit/4-bit scans, BitsetHNSW, and BudgetQuantHNSW sit on equal
 * compiled footing. v9 adds UpfrontSQ4FastScan: AVX2 vpshufb 16-entry LUT
 * accumulation over 32-vector transposed SQ4 blocks, with a scalar fallback.
 * v10 MaskSwitched-IVF lives in mask_switched_ivf.c and is linked into the
 * same shared library.
 */

#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#if defined(__AVX512F__)
#include <immintrin.h>
#define FA_HAVE_AVX512 1
#define FA_HAVE_AVX2 1
#elif defined(__AVX2__)
#include <immintrin.h>
#define FA_HAVE_AVX2 1
#endif

#define FA_ABI_VERSION 11
#define FA_FS_BLOCK 32
#define FA_ISA_AVX2 1
#define FA_ISA_AVX512 2
#define FA_ISA_FMA 4
#define FA_ISA_POPCNT 8
#define FA_ISA_FASTSCAN_AVX2 16
#define FA_MAX_HEAP 8192
#define FA_MAX_EF 1024

typedef struct {
    int n;
    int dim;
    int m;
    int m_max0;
    int max_level_cap;
    int n_words;
    int sq4_stride;
    int heap_cap;
    const float *vectors;
    int32_t *neigh0;
    int32_t *deg0;
    int32_t *neigh_u;
    int32_t *deg_u;
    int32_t *levels;
    int entry;
    int max_level;
    uint64_t *binary;
    uint8_t *sq4;
    float *vmin;
    float *scale;
    uint32_t *visited;
    uint32_t visit_gen;
    float *lut;
    uint64_t *query_words;
    double *cand_d;
    int32_t *cand_i;
    double *res_d;
    int32_t *res_i;
    int32_t *batch_ids;
    double *batch_d;
    int32_t *scratch_ids;
    double *scratch_d;
    int32_t *selected;
    int32_t *order_idx;
    int32_t *residual_ids;
    float *quant_scores;
    int32_t *quant_ids;
    uint8_t *sq4_fs;
    uint8_t *lut_u8;
    uint8_t *fs_scratch;
    uint32_t *fs_scores;
    uint8_t *match_mask;
    int n_fs_blocks;
    float lut_u8_scale;
} FAEngine;

int fa_c99_abi_version(void) { return FA_ABI_VERSION; }

void fa_pack_sq4_fastscan(FAEngine *eng);

int fa_get_isa_flags(void) {
    int flags = 0;
#if defined(__AVX2__)
    flags |= FA_ISA_AVX2;
#endif
#if defined(__AVX512F__)
    flags |= FA_ISA_AVX512;
#endif
#if defined(__FMA__)
    flags |= FA_ISA_FMA;
#endif
#if defined(__POPCNT__)
    flags |= FA_ISA_POPCNT;
#endif
#if defined(FA_HAVE_AVX2)
    flags |= FA_ISA_FASTSCAN_AVX2;
#endif
    return flags;
}

int fa_fastscan_uses_avx2(void) {
#if defined(FA_HAVE_AVX2)
    return 1;
#else
    return 0;
#endif
}

static float l2sq_ptrs(const float *a, const float *b, int dim) {
    int d = 0;
    float acc = 0.0f;
#if defined(FA_HAVE_AVX512)
    {
        __m512 vacc = _mm512_setzero_ps();
        for (; d + 16 <= dim; d += 16) {
            __m512 va = _mm512_loadu_ps(a + d);
            __m512 vb = _mm512_loadu_ps(b + d);
            __m512 diff = _mm512_sub_ps(va, vb);
            vacc = _mm512_fmadd_ps(diff, diff, vacc);
        }
        acc = _mm512_reduce_add_ps(vacc);
    }
#elif defined(FA_HAVE_AVX2)
    {
        __m256 vacc = _mm256_setzero_ps();
        for (; d + 8 <= dim; d += 8) {
            __m256 va = _mm256_loadu_ps(a + d);
            __m256 vb = _mm256_loadu_ps(b + d);
            __m256 diff = _mm256_sub_ps(va, vb);
            vacc = _mm256_add_ps(vacc, _mm256_mul_ps(diff, diff));
        }
        {
            float tmp[8];
            _mm256_storeu_ps(tmp, vacc);
            acc = tmp[0] + tmp[1] + tmp[2] + tmp[3] + tmp[4] + tmp[5] + tmp[6] + tmp[7];
        }
    }
#endif
    for (; d < dim; ++d) {
        float diff = a[d] - b[d];
        acc += diff * diff;
    }
    return acc;
}

static float l2sq_row(const float *vectors, int dim, int i, const float *query) {
    return l2sq_ptrs(vectors + (size_t)i * (size_t)dim, query, dim);
}

static float l2sq_pair(const float *vectors, int dim, int i, int j) {
    return l2sq_ptrs(
        vectors + (size_t)i * (size_t)dim, vectors + (size_t)j * (size_t)dim, dim
    );
}

static int better_min(double da, int ia, double db, int ib) {
    if (da < db) {
        return 1;
    }
    if (da > db) {
        return 0;
    }
    return ia < ib;
}

static int better_max(double da, int ia, double db, int ib) {
    if (da > db) {
        return 1;
    }
    if (da < db) {
        return 0;
    }
    return ia > ib;
}

static void min_sift_up(double *hd, int32_t *hi, int i) {
    while (i > 0) {
        int p = (i - 1) / 2;
        if (!better_min(hd[i], hi[i], hd[p], hi[p])) {
            break;
        }
        {
            double td = hd[p];
            int32_t ti = hi[p];
            hd[p] = hd[i];
            hi[p] = hi[i];
            hd[i] = td;
            hi[i] = ti;
        }
        i = p;
    }
}

static void min_sift_down(double *hd, int32_t *hi, int size, int i) {
    for (;;) {
        int left = 2 * i + 1;
        int right = left + 1;
        int best = i;
        if (left < size && better_min(hd[left], hi[left], hd[best], hi[best])) {
            best = left;
        }
        if (right < size && better_min(hd[right], hi[right], hd[best], hi[best])) {
            best = right;
        }
        if (best == i) {
            break;
        }
        {
            double td = hd[best];
            int32_t ti = hi[best];
            hd[best] = hd[i];
            hi[best] = hi[i];
            hd[i] = td;
            hi[i] = ti;
        }
        i = best;
    }
}

static int minheap_push(double *hd, int32_t *hi, int size, int cap, double dist, int idx) {
    if (size >= cap) {
        return size;
    }
    hd[size] = dist;
    hi[size] = idx;
    min_sift_up(hd, hi, size);
    return size + 1;
}

static int minheap_pop(double *hd, int32_t *hi, int size, double *dist, int32_t *idx) {
    *dist = hd[0];
    *idx = hi[0];
    size -= 1;
    if (size > 0) {
        hd[0] = hd[size];
        hi[0] = hi[size];
        min_sift_down(hd, hi, size, 0);
    }
    return size;
}

static void max_sift_up(double *hd, int32_t *hi, int i) {
    while (i > 0) {
        int p = (i - 1) / 2;
        if (!better_max(hd[i], hi[i], hd[p], hi[p])) {
            break;
        }
        {
            double td = hd[p];
            int32_t ti = hi[p];
            hd[p] = hd[i];
            hi[p] = hi[i];
            hd[i] = td;
            hi[i] = ti;
        }
        i = p;
    }
}

static void max_sift_down(double *hd, int32_t *hi, int size, int i) {
    for (;;) {
        int left = 2 * i + 1;
        int right = left + 1;
        int best = i;
        if (left < size && better_max(hd[left], hi[left], hd[best], hi[best])) {
            best = left;
        }
        if (right < size && better_max(hd[right], hi[right], hd[best], hi[best])) {
            best = right;
        }
        if (best == i) {
            break;
        }
        {
            double td = hd[best];
            int32_t ti = hi[best];
            hd[best] = hd[i];
            hi[best] = hi[i];
            hd[i] = td;
            hi[i] = ti;
        }
        i = best;
    }
}

static int maxheap_push(double *hd, int32_t *hi, int size, int cap, double dist, int idx) {
    if (size >= cap) {
        return size;
    }
    hd[size] = dist;
    hi[size] = idx;
    max_sift_up(hd, hi, size);
    return size + 1;
}

static int maxheap_pop(double *hd, int32_t *hi, int size) {
    size -= 1;
    if (size > 0) {
        hd[0] = hd[size];
        hi[0] = hi[size];
        max_sift_down(hd, hi, size, 0);
    }
    return size;
}

static void bump_visit(FAEngine *eng) {
    eng->visit_gen += 1;
    if (eng->visit_gen >= 4000000000u) {
        memset(eng->visited, 0, (size_t)eng->n * sizeof(uint32_t));
        eng->visit_gen = 1;
    }
}

static const int32_t *layer_neigh(const FAEngine *eng, int node, int layer, int *deg) {
    if (layer == 0) {
        *deg = eng->deg0[node];
        return eng->neigh0 + (size_t)node * (size_t)eng->m_max0;
    }
    *deg = eng->deg_u[(size_t)(layer - 1) * (size_t)eng->n + (size_t)node];
    return eng->neigh_u + (((size_t)(layer - 1) * (size_t)eng->n + (size_t)node) * (size_t)eng->m);
}

static void set_neighbors(FAEngine *eng, int node, int layer, const int32_t *ids, int n_ids) {
    int width = (layer == 0) ? eng->m_max0 : eng->m;
    int i;
    if (layer == 0) {
        int32_t *dst = eng->neigh0 + (size_t)node * (size_t)eng->m_max0;
        eng->deg0[node] = n_ids;
        for (i = 0; i < width; ++i) {
            dst[i] = (i < n_ids) ? ids[i] : -1;
        }
    } else {
        int32_t *dst =
            eng->neigh_u + (((size_t)(layer - 1) * (size_t)eng->n + (size_t)node) * (size_t)eng->m);
        eng->deg_u[(size_t)(layer - 1) * (size_t)eng->n + (size_t)node] = n_ids;
        for (i = 0; i < width; ++i) {
            dst[i] = (i < n_ids) ? ids[i] : -1;
        }
    }
}

static int select_neighbors_heuristic(
    FAEngine *eng, int node, const int32_t *cand_ids, const double *cand_dists, int n_cand, int m
) {
    int i;
    int selected = 0;
    if (n_cand <= 0) {
        return 0;
    }
    for (i = 0; i < n_cand; ++i) {
        eng->order_idx[i] = i;
    }
    for (i = 1; i < n_cand; ++i) {
        int key = eng->order_idx[i];
        int j = i - 1;
        while (j >= 0 && cand_dists[eng->order_idx[j]] > cand_dists[key]) {
            eng->order_idx[j + 1] = eng->order_idx[j];
            j -= 1;
        }
        eng->order_idx[j + 1] = key;
    }
    for (i = 0; i < n_cand && selected < m; ++i) {
        int ci = eng->order_idx[i];
        int cid = cand_ids[ci];
        int s;
        int good = 1;
        if (cid == node || cid < 0) {
            continue;
        }
        for (s = 0; s < selected; ++s) {
            if (l2sq_pair(eng->vectors, eng->dim, cid, eng->selected[s]) < (float)cand_dists[ci]) {
                good = 0;
                break;
            }
        }
        if (good) {
            eng->selected[selected++] = cid;
        }
    }
    if (selected < m) {
        for (i = 0; i < n_cand && selected < m; ++i) {
            int cid = cand_ids[eng->order_idx[i]];
            int s;
            int dup = 0;
            if (cid == node || cid < 0) {
                continue;
            }
            for (s = 0; s < selected; ++s) {
                if (eng->selected[s] == cid) {
                    dup = 1;
                    break;
                }
            }
            if (!dup) {
                eng->selected[selected++] = cid;
            }
        }
    }
    return selected;
}

static int greedy_closest(FAEngine *eng, const float *query, int entry, int layer, int64_t *evals,
                          int dist_budget, int *budget_abort) {
    int cur = entry;
    float cur_d;
    int hops = 0;
    int improved = 1;
    if (dist_budget > 0 && *evals >= dist_budget) {
        *budget_abort = 1;
        return cur;
    }
    cur_d = l2sq_row(eng->vectors, eng->dim, cur, query);
    *evals += 1;
    while (improved && hops < 64) {
        int deg;
        const int32_t *neigh;
        int j;
        if (dist_budget > 0 && *evals >= dist_budget) {
            *budget_abort = 1;
            break;
        }
        improved = 0;
        hops += 1;
        neigh = layer_neigh(eng, cur, layer, &deg);
        for (j = 0; j < deg; ++j) {
            int nb = neigh[j];
            float d;
            if (nb < 0) {
                continue;
            }
            if (dist_budget > 0 && *evals >= dist_budget) {
                *budget_abort = 1;
                break;
            }
            d = l2sq_row(eng->vectors, eng->dim, nb, query);
            *evals += 1;
            if (d < cur_d) {
                cur_d = d;
                cur = nb;
                improved = 1;
            }
        }
    }
    return cur;
}

static int search_layer_unfiltered(FAEngine *eng, const float *query, int entry, int ef, int layer,
                                   int64_t *evals) {
    int cand_size = 0;
    int res_size = 0;
    int cap = eng->heap_cap;
    bump_visit(eng);
    if (entry >= 0 && eng->visited[entry] != eng->visit_gen) {
        float d = l2sq_row(eng->vectors, eng->dim, entry, query);
        *evals += 1;
        eng->visited[entry] = eng->visit_gen;
        cand_size = minheap_push(eng->cand_d, eng->cand_i, cand_size, cap, d, entry);
        res_size = maxheap_push(eng->res_d, eng->res_i, res_size, cap, d, entry);
    }
    while (cand_size > 0) {
        double c_dist;
        int32_t c;
        double worst;
        int deg;
        const int32_t *neigh;
        int j;
        cand_size = minheap_pop(eng->cand_d, eng->cand_i, cand_size, &c_dist, &c);
        worst = (res_size > 0) ? eng->res_d[0] : 1.0e30;
        if (c_dist > worst && res_size >= ef) {
            break;
        }
        neigh = layer_neigh(eng, c, layer, &deg);
        for (j = 0; j < deg; ++j) {
            int nb = neigh[j];
            float d;
            if (nb < 0 || eng->visited[nb] == eng->visit_gen) {
                continue;
            }
            eng->visited[nb] = eng->visit_gen;
            d = l2sq_row(eng->vectors, eng->dim, nb, query);
            *evals += 1;
            worst = (res_size > 0) ? eng->res_d[0] : 1.0e30;
            if (d < worst || res_size < ef) {
                cand_size = minheap_push(eng->cand_d, eng->cand_i, cand_size, cap, d, nb);
                if (res_size < ef) {
                    res_size = maxheap_push(eng->res_d, eng->res_i, res_size, cap, d, nb);
                } else {
                    res_size = maxheap_pop(eng->res_d, eng->res_i, res_size);
                    res_size = maxheap_push(eng->res_d, eng->res_i, res_size, cap, d, nb);
                }
            }
        }
    }
    return res_size;
}

static void add_or_prune_reverse(FAEngine *eng, int src, int dst, int layer, int m_max) {
    int deg;
    const int32_t *neigh = layer_neigh(eng, dst, layer, &deg);
    int i;
    int n_cand = 0;
    int n_sel;
    for (i = 0; i < deg; ++i) {
        if (neigh[i] == src) {
            return;
        }
    }
    if (deg < m_max) {
        if (layer == 0) {
            eng->neigh0[(size_t)dst * (size_t)eng->m_max0 + (size_t)deg] = src;
            eng->deg0[dst] = deg + 1;
        } else {
            eng->neigh_u[(((size_t)(layer - 1) * (size_t)eng->n + (size_t)dst) * (size_t)eng->m) +
                         (size_t)deg] = src;
            eng->deg_u[(size_t)(layer - 1) * (size_t)eng->n + (size_t)dst] = deg + 1;
        }
        return;
    }
    for (i = 0; i < deg; ++i) {
        int nb = neigh[i];
        if (nb < 0) {
            continue;
        }
        eng->scratch_ids[n_cand] = nb;
        eng->scratch_d[n_cand] = l2sq_row(eng->vectors, eng->dim, nb, eng->vectors + (size_t)dst * (size_t)eng->dim);
        n_cand += 1;
    }
    eng->scratch_ids[n_cand] = src;
    eng->scratch_d[n_cand] = l2sq_row(eng->vectors, eng->dim, src, eng->vectors + (size_t)dst * (size_t)eng->dim);
    n_cand += 1;
    n_sel = select_neighbors_heuristic(eng, dst, eng->scratch_ids, eng->scratch_d, n_cand, m_max);
    set_neighbors(eng, dst, layer, eng->selected, n_sel);
}

static int extract_sorted(FAEngine *eng, int res_size, int k, int32_t *out_ids, double *out_dists) {
    int n = res_size;
    int i;
    int take;
    for (i = 0; i < n; ++i) {
        out_ids[i] = eng->res_i[i];
        out_dists[i] = eng->res_d[i];
    }
    for (i = 1; i < n; ++i) {
        int32_t kid = out_ids[i];
        double kd = out_dists[i];
        int j = i - 1;
        while (j >= 0 && out_dists[j] > kd) {
            out_ids[j + 1] = out_ids[j];
            out_dists[j + 1] = out_dists[j];
            j -= 1;
        }
        out_ids[j + 1] = kid;
        out_dists[j + 1] = kd;
    }
    take = n;
    if (k > 0 && take > k) {
        take = k;
    }
    return take;
}

FAEngine *fa_engine_create(int n, int dim, int m, int max_level_cap) {
    FAEngine *eng;
    int heap_cap;
    if (n <= 0 || dim <= 0 || m <= 0 || max_level_cap <= 0) {
        return NULL;
    }
    eng = (FAEngine *)calloc(1, sizeof(FAEngine));
    if (eng == NULL) {
        return NULL;
    }
    heap_cap = FA_MAX_HEAP;
    eng->n = n;
    eng->dim = dim;
    eng->m = m;
    eng->m_max0 = m * 2;
    eng->max_level_cap = max_level_cap;
    eng->n_words = (dim + 63) / 64;
    eng->sq4_stride = (dim + 1) / 2;
    eng->heap_cap = heap_cap;
    eng->entry = -1;
    eng->max_level = -1;
    eng->n_fs_blocks = (n + FA_FS_BLOCK - 1) / FA_FS_BLOCK;
    eng->lut_u8_scale = 1.0f;
    eng->visited = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
    eng->visit_gen = 1;
    eng->lut = (float *)malloc((size_t)dim * 16u * sizeof(float));
    eng->query_words = (uint64_t *)malloc((size_t)eng->n_words * sizeof(uint64_t));
    eng->cand_d = (double *)malloc((size_t)heap_cap * sizeof(double));
    eng->cand_i = (int32_t *)malloc((size_t)heap_cap * sizeof(int32_t));
    eng->res_d = (double *)malloc((size_t)heap_cap * sizeof(double));
    eng->res_i = (int32_t *)malloc((size_t)heap_cap * sizeof(int32_t));
    eng->batch_ids = (int32_t *)malloc(2048u * sizeof(int32_t));
    eng->batch_d = (double *)malloc(2048u * sizeof(double));
    eng->scratch_ids = (int32_t *)malloc((size_t)heap_cap * sizeof(int32_t));
    eng->scratch_d = (double *)malloc((size_t)heap_cap * sizeof(double));
    eng->selected = (int32_t *)malloc((size_t)eng->m_max0 * sizeof(int32_t));
    eng->order_idx = (int32_t *)malloc((size_t)heap_cap * sizeof(int32_t));
    eng->residual_ids = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    eng->quant_scores = (float *)malloc((size_t)n * sizeof(float));
    eng->quant_ids = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    eng->sq4_fs = (uint8_t *)calloc((size_t)eng->n_fs_blocks * (size_t)eng->sq4_stride * FA_FS_BLOCK,
                                    sizeof(uint8_t));
    eng->lut_u8 = (uint8_t *)malloc((size_t)dim * 16u);
    eng->fs_scratch = (uint8_t *)malloc((size_t)eng->sq4_stride * FA_FS_BLOCK);
    eng->fs_scores = (uint32_t *)malloc((size_t)n * sizeof(uint32_t));
    eng->match_mask = (uint8_t *)calloc((size_t)n, sizeof(uint8_t));
    if (eng->visited == NULL || eng->lut == NULL || eng->query_words == NULL || eng->cand_d == NULL ||
        eng->cand_i == NULL || eng->res_d == NULL || eng->res_i == NULL || eng->residual_ids == NULL ||
        eng->quant_scores == NULL || eng->quant_ids == NULL || eng->sq4_fs == NULL ||
        eng->lut_u8 == NULL || eng->fs_scratch == NULL || eng->fs_scores == NULL ||
        eng->match_mask == NULL) {
        return eng;
    }
    return eng;
}

void fa_engine_free(FAEngine *eng) {
    if (eng == NULL) {
        return;
    }
    free(eng->visited);
    free(eng->lut);
    free(eng->query_words);
    free(eng->cand_d);
    free(eng->cand_i);
    free(eng->res_d);
    free(eng->res_i);
    free(eng->batch_ids);
    free(eng->batch_d);
    free(eng->scratch_ids);
    free(eng->scratch_d);
    free(eng->selected);
    free(eng->order_idx);
    free(eng->residual_ids);
    free(eng->quant_scores);
    free(eng->quant_ids);
    free(eng->sq4_fs);
    free(eng->lut_u8);
    free(eng->fs_scratch);
    free(eng->fs_scores);
    free(eng->match_mask);
    free(eng);
}

void fa_engine_set_vectors(FAEngine *eng, const float *vectors) {
    if (eng != NULL) {
        eng->vectors = vectors;
    }
}

void fa_engine_set_graph(FAEngine *eng, int32_t *neigh0, int32_t *deg0, int32_t *neigh_u, int32_t *deg_u,
                         int32_t *levels, int entry, int max_level) {
    if (eng == NULL) {
        return;
    }
    eng->neigh0 = neigh0;
    eng->deg0 = deg0;
    eng->neigh_u = neigh_u;
    eng->deg_u = deg_u;
    eng->levels = levels;
    eng->entry = entry;
    eng->max_level = max_level;
}

void fa_engine_set_binary(FAEngine *eng, uint64_t *packed) {
    if (eng != NULL) {
        eng->binary = packed;
    }
}

void fa_engine_set_sq4(FAEngine *eng, uint8_t *packed, float *vmin, float *scale) {
    if (eng == NULL) {
        return;
    }
    eng->sq4 = packed;
    eng->vmin = vmin;
    eng->scale = scale;
    fa_pack_sq4_fastscan(eng);
}

int fa_engine_entry(const FAEngine *eng) { return eng == NULL ? -1 : eng->entry; }

int fa_engine_max_level(const FAEngine *eng) { return eng == NULL ? -1 : eng->max_level; }

void fa_pack_binary(const float *vectors, int n, int dim, uint64_t *packed) {
    int n_words = (dim + 63) / 64;
    int i;
    for (i = 0; i < n; ++i) {
        int w;
        const float *row = vectors + (size_t)i * (size_t)dim;
        for (w = 0; w < n_words; ++w) {
            uint64_t word = 0;
            int b;
            int base = w * 64;
            for (b = 0; b < 64; ++b) {
                int d = base + b;
                if (d >= dim) {
                    break;
                }
                if (row[d] >= 0.0f) {
                    word |= (uint64_t)1 << b;
                }
            }
            packed[(size_t)i * (size_t)n_words + (size_t)w] = word;
        }
    }
}

static void pack_query_binary(const float *query, int dim, uint64_t *out, int n_words) {
    int w;
    for (w = 0; w < n_words; ++w) {
        uint64_t word = 0;
        int b;
        int base = w * 64;
        for (b = 0; b < 64; ++b) {
            int d = base + b;
            if (d >= dim) {
                break;
            }
            if (query[d] >= 0.0f) {
                word |= (uint64_t)1 << b;
            }
        }
        out[w] = word;
    }
}

void fa_compute_sq4_params(const float *vectors, int n, int dim, float *vmin, float *scale) {
    int d;
    int i;
    for (d = 0; d < dim; ++d) {
        float mn = vectors[d];
        float mx = vectors[d];
        for (i = 1; i < n; ++i) {
            float v = vectors[(size_t)i * (size_t)dim + (size_t)d];
            if (v < mn) {
                mn = v;
            }
            if (v > mx) {
                mx = v;
            }
        }
        vmin[d] = mn;
        scale[d] = (mx - mn) > 1.0e-8f ? (mx - mn) : 1.0e-8f;
    }
}

void fa_pack_sq4(const float *vectors, int n, int dim, const float *vmin, const float *scale,
                 uint8_t *packed) {
    int stride = (dim + 1) / 2;
    int i;
    for (i = 0; i < n; ++i) {
        const float *row = vectors + (size_t)i * (size_t)dim;
        int b;
        for (b = 0; b < stride; ++b) {
            int d0 = 2 * b;
            int d1 = d0 + 1;
            int c0;
            int c1 = 0;
            float q0 = (row[d0] - vmin[d0]) / scale[d0] * 15.0f;
            if (q0 < 0.0f) {
                q0 = 0.0f;
            }
            if (q0 > 15.0f) {
                q0 = 15.0f;
            }
            c0 = (int)(q0 + 0.5f);
            if (d1 < dim) {
                float q1 = (row[d1] - vmin[d1]) / scale[d1] * 15.0f;
                if (q1 < 0.0f) {
                    q1 = 0.0f;
                }
                if (q1 > 15.0f) {
                    q1 = 15.0f;
                }
                c1 = (int)(q1 + 0.5f);
            }
            packed[(size_t)i * (size_t)stride + (size_t)b] = (uint8_t)((c0 & 15) | ((c1 & 15) << 4));
        }
    }
}

static void build_sq4_lut(FAEngine *eng, const float *query) {
    int d;
    for (d = 0; d < eng->dim; ++d) {
        int c;
        float inv = eng->scale[d] / 15.0f;
        for (c = 0; c < 16; ++c) {
            float recon = eng->vmin[d] + inv * (float)c;
            float diff = query[d] - recon;
            eng->lut[d * 16 + c] = diff * diff;
        }
    }
}

static float hamming_one(const FAEngine *eng, int id) {
    int acc = 0;
    int w;
    const uint64_t *row = eng->binary + (size_t)id * (size_t)eng->n_words;
    for (w = 0; w < eng->n_words; ++w) {
        acc += __builtin_popcountll(row[w] ^ eng->query_words[w]);
    }
    return (float)acc;
}

static float sq4_one(const FAEngine *eng, int id) {
    float acc = 0.0f;
    int b;
    const uint8_t *row = eng->sq4 + (size_t)id * (size_t)eng->sq4_stride;
    for (b = 0; b < eng->sq4_stride; ++b) {
        uint8_t byte = row[b];
        int d0 = 2 * b;
        int d1 = d0 + 1;
        acc += eng->lut[d0 * 16 + (byte & 15)];
        if (d1 < eng->dim) {
            acc += eng->lut[d1 * 16 + ((byte >> 4) & 15)];
        }
    }
    return acc;
}

static int topk_from_scores(const int32_t *ids, const float *scores, int n_ids, int take, int32_t *out_ids) {
    double hd[FA_MAX_HEAP];
    int32_t hi[FA_MAX_HEAP];
    int size = 0;
    int t;
    int cap;
    if (take > FA_MAX_HEAP) {
        take = FA_MAX_HEAP;
    }
    cap = take;
    if (take >= n_ids) {
        for (t = 0; t < n_ids; ++t) {
            out_ids[t] = ids[t];
        }
        return n_ids;
    }
    for (t = 0; t < n_ids; ++t) {
        double s = (double)scores[t];
        int id = ids[t];
        if (size < cap) {
            size = maxheap_push(hd, hi, size, cap, s, id);
        } else if (s < hd[0] || (s == hd[0] && id < hi[0])) {
            size = maxheap_pop(hd, hi, size);
            size = maxheap_push(hd, hi, size, cap, s, id);
        }
    }
    for (t = 0; t < size; ++t) {
        out_ids[t] = hi[t];
    }
    return size;
}

int fa_exact_scan(FAEngine *eng, const float *query, const int32_t *ids, int n_ids, int k,
                  int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    double hd[FA_MAX_HEAP];
    int32_t hi[FA_MAX_HEAP];
    int size = 0;
    int t;
    int take;
    int cap;
    *dist_evals = 0;
    if (eng == NULL || n_ids <= 0 || k <= 0) {
        return 0;
    }
    take = k;
    if (take > n_ids) {
        take = n_ids;
    }
    if (take > FA_MAX_HEAP) {
        take = FA_MAX_HEAP;
    }
    cap = take;
    for (t = 0; t < n_ids; ++t) {
        int id = ids[t];
        double d;
        if (id < 0 || id >= eng->n) {
            continue;
        }
        d = (double)l2sq_row(eng->vectors, eng->dim, id, query);
        *dist_evals += 1;
        if (size < cap) {
            size = maxheap_push(hd, hi, size, cap, d, id);
        } else if (d < hd[0] || (d == hd[0] && id < hi[0])) {
            size = maxheap_pop(hd, hi, size);
            size = maxheap_push(hd, hi, size, cap, d, id);
        }
    }
    for (t = 0; t < size; ++t) {
        out_ids[t] = hi[t];
        out_dists[t] = hd[t];
    }
    for (t = 1; t < size; ++t) {
        int32_t kid = out_ids[t];
        double kd = out_dists[t];
        int j = t - 1;
        while (j >= 0 && out_dists[j] > kd) {
            out_ids[j + 1] = out_ids[j];
            out_dists[j + 1] = out_dists[j];
            j -= 1;
        }
        out_ids[j + 1] = kid;
        out_dists[j + 1] = kd;
    }
    return size;
}

static int rerank_candidates(FAEngine *eng, const float *query, const int32_t *cand, int n_cand, int k,
                             int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    int64_t extra = 0;
    int n = fa_exact_scan(eng, query, cand, n_cand, k, out_ids, out_dists, &extra);
    *dist_evals += extra;
    return n;
}

int fa_upfront_binary(FAEngine *eng, const float *query, const int32_t *ids, int n_ids, int k, int rerank_k,
                      int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    int t;
    int take;
    int n_cand;
    *dist_evals = 0;
    if (eng == NULL || eng->binary == NULL || n_ids <= 0) {
        return 0;
    }
    if (n_ids <= k || n_ids <= 64) {
        return fa_exact_scan(eng, query, ids, n_ids, k, out_ids, out_dists, dist_evals);
    }
    pack_query_binary(query, eng->dim, eng->query_words, eng->n_words);
    for (t = 0; t < n_ids; ++t) {
        int id = ids[t];
        eng->quant_ids[t] = id;
        eng->quant_scores[t] = hamming_one(eng, id);
    }
    *dist_evals = n_ids;
    take = rerank_k;
    if (take < k) {
        take = k;
    }
    if (take > n_ids) {
        take = n_ids;
    }
    n_cand = topk_from_scores(eng->quant_ids, eng->quant_scores, n_ids, take, eng->residual_ids);
    return rerank_candidates(eng, query, eng->residual_ids, n_cand, k, out_ids, out_dists, dist_evals);
}

int fa_upfront_sq4(FAEngine *eng, const float *query, const int32_t *ids, int n_ids, int k, int rerank_k,
                   int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    int t;
    int take;
    int n_cand;
    *dist_evals = 0;
    if (eng == NULL || eng->sq4 == NULL || n_ids <= 0) {
        return 0;
    }
    if (n_ids <= k || n_ids <= 64) {
        return fa_exact_scan(eng, query, ids, n_ids, k, out_ids, out_dists, dist_evals);
    }
    build_sq4_lut(eng, query);
    for (t = 0; t < n_ids; ++t) {
        int id = ids[t];
        eng->quant_ids[t] = id;
        eng->quant_scores[t] = sq4_one(eng, id);
    }
    *dist_evals = n_ids;
    take = rerank_k;
    if (take < k) {
        take = k;
    }
    if (take > n_ids) {
        take = n_ids;
    }
    n_cand = topk_from_scores(eng->quant_ids, eng->quant_scores, n_ids, take, eng->residual_ids);
    return rerank_candidates(eng, query, eng->residual_ids, n_cand, k, out_ids, out_dists, dist_evals);
}

void fa_pack_sq4_fastscan(FAEngine *eng) {
    int i;
    int p;
    if (eng == NULL || eng->sq4 == NULL || eng->sq4_fs == NULL) {
        return;
    }
    memset(eng->sq4_fs, 0,
           (size_t)eng->n_fs_blocks * (size_t)eng->sq4_stride * (size_t)FA_FS_BLOCK);
    for (i = 0; i < eng->n; ++i) {
        int block = i / FA_FS_BLOCK;
        int lane = i % FA_FS_BLOCK;
        const uint8_t *row = eng->sq4 + (size_t)i * (size_t)eng->sq4_stride;
        uint8_t *dst = eng->sq4_fs + ((size_t)block * (size_t)eng->sq4_stride) * (size_t)FA_FS_BLOCK;
        for (p = 0; p < eng->sq4_stride; ++p) {
            dst[(size_t)p * (size_t)FA_FS_BLOCK + (size_t)lane] = row[p];
        }
    }
}

static void build_sq4_lut_u8(FAEngine *eng, const float *query) {
    int i;
    int nlut;
    float mx = 0.0f;
    build_sq4_lut(eng, query);
    nlut = eng->dim * 16;
    for (i = 0; i < nlut; ++i) {
        if (eng->lut[i] > mx) {
            mx = eng->lut[i];
        }
    }
    eng->lut_u8_scale = (mx > 1.0e-20f) ? (255.0f / mx) : 1.0f;
    for (i = 0; i < nlut; ++i) {
        int q = (int)(eng->lut[i] * eng->lut_u8_scale + 0.5f);
        if (q < 0) {
            q = 0;
        }
        if (q > 255) {
            q = 255;
        }
        eng->lut_u8[i] = (uint8_t)q;
    }
}

static void gather_transpose_32(const FAEngine *eng, const int32_t *ids, int n_take, uint8_t *scratch) {
    int v;
    int p;
    const uint8_t *rows[FA_FS_BLOCK];
    memset(scratch, 0, (size_t)eng->sq4_stride * (size_t)FA_FS_BLOCK);
    for (v = 0; v < FA_FS_BLOCK; ++v) {
        rows[v] = NULL;
    }
    for (v = 0; v < n_take; ++v) {
        int id = ids[v];
        if (id >= 0 && id < eng->n) {
            rows[v] = eng->sq4 + (size_t)id * (size_t)eng->sq4_stride;
        }
    }
    for (p = 0; p < eng->sq4_stride; ++p) {
        uint8_t *dst = scratch + (size_t)p * (size_t)FA_FS_BLOCK;
        for (v = 0; v < n_take; ++v) {
            if (rows[v] != NULL) {
                dst[v] = rows[v][p];
            }
        }
    }
}

static void fastscan_block_scalar(const uint8_t *codes, const uint8_t *lut_u8, int dim, int n_pairs,
                                  uint32_t *out32) {
    int v;
    for (v = 0; v < FA_FS_BLOCK; ++v) {
        uint32_t acc = 0;
        int p;
        for (p = 0; p < n_pairs; ++p) {
            uint8_t byte = codes[(size_t)p * (size_t)FA_FS_BLOCK + (size_t)v];
            int d0 = 2 * p;
            int d1 = d0 + 1;
            acc += (uint32_t)lut_u8[d0 * 16 + (byte & 15)];
            if (d1 < dim) {
                acc += (uint32_t)lut_u8[d1 * 16 + ((byte >> 4) & 15)];
            }
        }
        out32[v] = acc;
    }
}

#if defined(FA_HAVE_AVX2)
static void fastscan_flush_u16(__m256i acc, __m256i *sum_lo, __m256i *sum_hi) {
    *sum_lo = _mm256_add_epi32(*sum_lo, _mm256_cvtepu16_epi32(_mm256_castsi256_si128(acc)));
    *sum_hi = _mm256_add_epi32(*sum_hi, _mm256_cvtepu16_epi32(_mm256_extracti128_si256(acc, 1)));
}

static void fastscan_block_avx2(const uint8_t *codes, const uint8_t *lut_u8, int dim, int n_pairs,
                                uint32_t *out32) {
    __m256i acc0 = _mm256_setzero_si256();
    __m256i acc1 = _mm256_setzero_si256();
    __m256i sum0_lo = _mm256_setzero_si256();
    __m256i sum0_hi = _mm256_setzero_si256();
    __m256i sum1_lo = _mm256_setzero_si256();
    __m256i sum1_hi = _mm256_setzero_si256();
    const __m256i nibble = _mm256_set1_epi8(0x0f);
    int p;
    int since_flush = 0;
    uint32_t tmp[32];
    for (p = 0; p < n_pairs; ++p) {
        int d0 = 2 * p;
        int d1 = d0 + 1;
        __m256i packed = _mm256_loadu_si256((const __m256i *)(codes + (size_t)p * (size_t)FA_FS_BLOCK));
        __m256i lo = _mm256_and_si256(packed, nibble);
        __m256i hi = _mm256_and_si256(_mm256_srli_epi16(packed, 4), nibble);
        __m128i lut0 = _mm_loadu_si128((const __m128i *)(lut_u8 + d0 * 16));
        __m256i dist0 = _mm256_shuffle_epi8(_mm256_broadcastsi128_si256(lut0), lo);
        acc0 = _mm256_add_epi16(acc0, _mm256_cvtepu8_epi16(_mm256_castsi256_si128(dist0)));
        acc1 = _mm256_add_epi16(acc1, _mm256_cvtepu8_epi16(_mm256_extracti128_si256(dist0, 1)));
        if (d1 < dim) {
            __m128i lut1 = _mm_loadu_si128((const __m128i *)(lut_u8 + d1 * 16));
            __m256i dist1 = _mm256_shuffle_epi8(_mm256_broadcastsi128_si256(lut1), hi);
            acc0 = _mm256_add_epi16(acc0, _mm256_cvtepu8_epi16(_mm256_castsi256_si128(dist1)));
            acc1 = _mm256_add_epi16(acc1, _mm256_cvtepu8_epi16(_mm256_extracti128_si256(dist1, 1)));
            since_flush += 2;
        } else {
            since_flush += 1;
        }
        if (since_flush >= 128) {
            fastscan_flush_u16(acc0, &sum0_lo, &sum0_hi);
            fastscan_flush_u16(acc1, &sum1_lo, &sum1_hi);
            acc0 = _mm256_setzero_si256();
            acc1 = _mm256_setzero_si256();
            since_flush = 0;
        }
    }
    if (since_flush > 0) {
        fastscan_flush_u16(acc0, &sum0_lo, &sum0_hi);
        fastscan_flush_u16(acc1, &sum1_lo, &sum1_hi);
    }
    _mm256_storeu_si256((__m256i *)(tmp + 0), sum0_lo);
    _mm256_storeu_si256((__m256i *)(tmp + 8), sum0_hi);
    _mm256_storeu_si256((__m256i *)(tmp + 16), sum1_lo);
    _mm256_storeu_si256((__m256i *)(tmp + 24), sum1_hi);
    memcpy(out32, tmp, sizeof(tmp));
}
#endif

static void fastscan_block(const uint8_t *codes, const uint8_t *lut_u8, int dim, int n_pairs,
                           uint32_t *out32) {
#if defined(FA_HAVE_AVX2)
    fastscan_block_avx2(codes, lut_u8, dim, n_pairs, out32);
#else
    fastscan_block_scalar(codes, lut_u8, dim, n_pairs, out32);
#endif
}

int fa_fastscan_block_parity(FAEngine *eng, const float *query, int block, uint32_t *avx_or_active,
                             uint32_t *scalar_ref) {
    uint32_t scalar_scores[FA_FS_BLOCK];
    uint32_t active_scores[FA_FS_BLOCK];
    const uint8_t *codes;
    if (eng == NULL || eng->sq4_fs == NULL || block < 0 || block >= eng->n_fs_blocks) {
        return -1;
    }
    build_sq4_lut_u8(eng, query);
    codes = eng->sq4_fs + ((size_t)block * (size_t)eng->sq4_stride) * (size_t)FA_FS_BLOCK;
    fastscan_block_scalar(codes, eng->lut_u8, eng->dim, eng->sq4_stride, scalar_scores);
    fastscan_block(codes, eng->lut_u8, eng->dim, eng->sq4_stride, active_scores);
    if (avx_or_active != NULL) {
        memcpy(avx_or_active, active_scores, sizeof(active_scores));
    }
    if (scalar_ref != NULL) {
        memcpy(scalar_ref, scalar_scores, sizeof(scalar_scores));
    }
    return FA_FS_BLOCK;
}

static uint32_t sq4_u8_one(const FAEngine *eng, int id) {
    uint32_t acc = 0;
    int b;
    const uint8_t *row;
    if (id < 0 || id >= eng->n) {
        return 0;
    }
    row = eng->sq4 + (size_t)id * (size_t)eng->sq4_stride;
    for (b = 0; b < eng->sq4_stride; ++b) {
        uint8_t byte = row[b];
        int d0 = 2 * b;
        int d1 = d0 + 1;
        acc += (uint32_t)eng->lut_u8[d0 * 16 + (byte & 15)];
        if (d1 < eng->dim) {
            acc += (uint32_t)eng->lut_u8[d1 * 16 + ((byte >> 4) & 15)];
        }
    }
    return acc;
}

static int ids_are_full_block(const int32_t *ids, int n_take) {
    int t;
    int base;
    if (n_take != FA_FS_BLOCK) {
        return 0;
    }
    base = ids[0];
    if (base < 0 || (base % FA_FS_BLOCK) != 0) {
        return 0;
    }
    for (t = 1; t < FA_FS_BLOCK; ++t) {
        if (ids[t] != base + t) {
            return 0;
        }
    }
    return 1;
}

static void fastscan_score_ids(FAEngine *eng, const int32_t *ids, int n_ids) {
    int t = 0;
    uint32_t block_scores[FA_FS_BLOCK];
    /* Filtered match ids are consumed in order. Full aligned 32-id runs use the
     * pre-transposed FastScan blocks; otherwise gather-32-then-transpose keeps
     * vpshufb on arbitrary Roaring subsets without scanning non-matching ids. */
    while (t < n_ids) {
        int n_take = n_ids - t;
        int v;
        if (n_take > FA_FS_BLOCK) {
            n_take = FA_FS_BLOCK;
        }
        if (ids_are_full_block(ids + t, n_take) && ids[t] + FA_FS_BLOCK <= eng->n) {
            int block = ids[t] / FA_FS_BLOCK;
            fastscan_block(eng->sq4_fs + ((size_t)block * (size_t)eng->sq4_stride) * (size_t)FA_FS_BLOCK,
                           eng->lut_u8, eng->dim, eng->sq4_stride, block_scores);
        } else if (n_take >= 8) {
            gather_transpose_32(eng, ids + t, n_take, eng->fs_scratch);
            fastscan_block(eng->fs_scratch, eng->lut_u8, eng->dim, eng->sq4_stride, block_scores);
        } else {
            for (v = 0; v < n_take; ++v) {
                block_scores[v] = sq4_u8_one(eng, ids[t + v]);
            }
        }
        for (v = 0; v < n_take; ++v) {
            eng->quant_ids[t + v] = ids[t + v];
            eng->quant_scores[t + v] = (float)block_scores[v];
        }
        t += n_take;
    }
}

int fa_sq4_fastscan_scores(FAEngine *eng, const float *query, const int32_t *ids, int n_ids,
                           float *out_scores) {
    int t;
    if (eng == NULL || eng->sq4 == NULL || n_ids <= 0 || out_scores == NULL) {
        return 0;
    }
    build_sq4_lut_u8(eng, query);
    fastscan_score_ids(eng, ids, n_ids);
    for (t = 0; t < n_ids; ++t) {
        out_scores[t] = eng->quant_scores[t];
    }
    return n_ids;
}

int fa_sq4_scalar_scores(FAEngine *eng, const float *query, const int32_t *ids, int n_ids,
                         float *out_scores) {
    int t;
    if (eng == NULL || eng->sq4 == NULL || n_ids <= 0 || out_scores == NULL) {
        return 0;
    }
    build_sq4_lut(eng, query);
    for (t = 0; t < n_ids; ++t) {
        out_scores[t] = sq4_one(eng, ids[t]);
    }
    return n_ids;
}

int fa_upfront_sq4_fastscan(FAEngine *eng, const float *query, const int32_t *ids, int n_ids, int k,
                            int rerank_k, int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    int take;
    int n_cand;
    *dist_evals = 0;
    if (eng == NULL || eng->sq4 == NULL || n_ids <= 0) {
        return 0;
    }
    if (n_ids <= k || n_ids <= 64) {
        return fa_exact_scan(eng, query, ids, n_ids, k, out_ids, out_dists, dist_evals);
    }
    build_sq4_lut_u8(eng, query);
    fastscan_score_ids(eng, ids, n_ids);
    *dist_evals = n_ids;
    take = rerank_k;
    if (take < k) {
        take = k;
    }
    if (take > n_ids) {
        take = n_ids;
    }
    n_cand = topk_from_scores(eng->quant_ids, eng->quant_scores, n_ids, take, eng->residual_ids);
    return rerank_candidates(eng, query, eng->residual_ids, n_cand, k, out_ids, out_dists, dist_evals);
}

int fa_hnsw_build(FAEngine *eng, const int32_t *order, const int32_t *levels, int ef_construction) {
    int i;
    int n;
    if (eng == NULL || eng->vectors == NULL || eng->neigh0 == NULL) {
        return -1;
    }
    n = eng->n;
    for (i = 0; i < n; ++i) {
        eng->levels[i] = levels[i];
        eng->deg0[i] = 0;
        memset(eng->neigh0 + (size_t)i * (size_t)eng->m_max0, 0xff,
               (size_t)eng->m_max0 * sizeof(int32_t));
    }
    {
        int layer;
        for (layer = 0; layer < eng->max_level_cap; ++layer) {
            int node;
            for (node = 0; node < n; ++node) {
                eng->deg_u[(size_t)layer * (size_t)n + (size_t)node] = 0;
                memset(eng->neigh_u + (((size_t)layer * (size_t)n + (size_t)node) * (size_t)eng->m), 0xff,
                       (size_t)eng->m * sizeof(int32_t));
            }
        }
    }
    eng->entry = -1;
    eng->max_level = -1;
    if (ef_construction < 1) {
        ef_construction = 1;
    }
    if (ef_construction > FA_MAX_EF) {
        ef_construction = FA_MAX_EF;
    }
    for (i = 0; i < n; ++i) {
        int node = order[i];
        int level = levels[node];
        const float *query = eng->vectors + (size_t)node * (size_t)eng->dim;
        int64_t evals = 0;
        int dummy_abort = 0;
        int cur;
        int top;
        int layer;
        if (level >= eng->max_level_cap) {
            level = eng->max_level_cap - 1;
            eng->levels[node] = level;
        }
        if (eng->entry < 0) {
            eng->entry = node;
            eng->max_level = level;
            continue;
        }
        cur = eng->entry;
        for (layer = eng->max_level; layer > level; --layer) {
            cur = greedy_closest(eng, query, cur, layer, &evals, 0, &dummy_abort);
        }
        top = (level < eng->max_level) ? level : eng->max_level;
        for (layer = top; layer >= 0; --layer) {
            int res_size;
            int n_cand = 0;
            int n_sel;
            int m_layer = (layer == 0) ? eng->m_max0 : eng->m;
            int r;
            int best_i = cur;
            double best_d = 1.0e30;
            res_size = search_layer_unfiltered(eng, query, cur, ef_construction, layer, &evals);
            for (r = 0; r < res_size; ++r) {
                int cid = eng->res_i[r];
                if (cid == node) {
                    continue;
                }
                eng->scratch_ids[n_cand] = cid;
                eng->scratch_d[n_cand] = eng->res_d[r];
                n_cand += 1;
                if (eng->res_d[r] < best_d) {
                    best_d = eng->res_d[r];
                    best_i = cid;
                }
            }
            n_sel = select_neighbors_heuristic(eng, node, eng->scratch_ids, eng->scratch_d, n_cand, m_layer);
            set_neighbors(eng, node, layer, eng->selected, n_sel);
            for (r = 0; r < n_sel; ++r) {
                eng->batch_ids[r] = eng->selected[r];
            }
            for (r = 0; r < n_sel; ++r) {
                add_or_prune_reverse(eng, node, eng->batch_ids[r], layer, m_layer);
            }
            cur = best_i;
        }
        if (level > eng->max_level) {
            eng->entry = node;
            eng->max_level = level;
        }
    }
    return 0;
}

int fa_unfiltered_search(FAEngine *eng, const float *query, int ef, int k, int32_t *out_ids,
                         double *out_dists, int64_t *dist_evals, int32_t *hops) {
    int cur;
    int dummy_abort = 0;
    int layer;
    int res_size;
    *dist_evals = 0;
    *hops = 0;
    if (eng == NULL || eng->entry < 0) {
        return 0;
    }
    cur = eng->entry;
    for (layer = eng->max_level; layer > 0; --layer) {
        cur = greedy_closest(eng, query, cur, layer, dist_evals, 0, &dummy_abort);
        *hops += 1;
    }
    res_size = search_layer_unfiltered(eng, query, cur, ef, 0, dist_evals);
    return extract_sorted(eng, res_size, k, out_ids, out_dists);
}

static int search_layer_bitset(FAEngine *eng, const float *query, int entry, int ef, const uint8_t *mask,
                               int64_t *evals, int dist_budget, int *budget_abort, int32_t *hops) {
    int cand_size = 0;
    int res_size = 0;
    int cap = eng->heap_cap;
    bump_visit(eng);
    if (entry >= 0 && eng->visited[entry] != eng->visit_gen) {
        float d;
        if (dist_budget > 0 && *evals >= dist_budget) {
            *budget_abort = 1;
            return 0;
        }
        d = l2sq_row(eng->vectors, eng->dim, entry, query);
        *evals += 1;
        eng->visited[entry] = eng->visit_gen;
        cand_size = minheap_push(eng->cand_d, eng->cand_i, cand_size, cap, d, entry);
        if (mask[entry]) {
            res_size = maxheap_push(eng->res_d, eng->res_i, res_size, cap, d, entry);
        }
    }
    while (cand_size > 0) {
        double c_dist;
        int32_t c;
        double worst;
        int deg;
        const int32_t *neigh;
        int j;
        if (*budget_abort) {
            break;
        }
        cand_size = minheap_pop(eng->cand_d, eng->cand_i, cand_size, &c_dist, &c);
        worst = (res_size > 0) ? eng->res_d[0] : 1.0e30;
        if (c_dist > worst && res_size >= ef) {
            break;
        }
        *hops += 1;
        neigh = layer_neigh(eng, c, 0, &deg);
        for (j = 0; j < deg; ++j) {
            int nb = neigh[j];
            float d;
            int is_auth;
            if (nb < 0 || eng->visited[nb] == eng->visit_gen) {
                continue;
            }
            if (dist_budget > 0 && *evals >= dist_budget) {
                *budget_abort = 1;
                break;
            }
            eng->visited[nb] = eng->visit_gen;
            d = l2sq_row(eng->vectors, eng->dim, nb, query);
            *evals += 1;
            is_auth = mask[nb] != 0;
            worst = (res_size > 0) ? eng->res_d[0] : 1.0e30;
            if (d < worst || res_size < ef || cand_size < ef) {
                cand_size = minheap_push(eng->cand_d, eng->cand_i, cand_size, cap, d, nb);
            }
            if (is_auth && (d < worst || res_size < ef)) {
                if (res_size < ef) {
                    res_size = maxheap_push(eng->res_d, eng->res_i, res_size, cap, d, nb);
                } else {
                    res_size = maxheap_pop(eng->res_d, eng->res_i, res_size);
                    res_size = maxheap_push(eng->res_d, eng->res_i, res_size, cap, d, nb);
                }
            }
        }
    }
    return res_size;
}

int fa_bitset_search(FAEngine *eng, const float *query, const uint8_t *mask, int ef, int k,
                     int32_t *out_ids, double *out_dists, int64_t *dist_evals, int32_t *hops) {
    int cur;
    int dummy_abort = 0;
    int layer;
    int res_size;
    *dist_evals = 0;
    *hops = 0;
    if (eng == NULL || eng->entry < 0) {
        return 0;
    }
    if (ef < k) {
        ef = k;
    }
    if (ef > FA_MAX_EF) {
        ef = FA_MAX_EF;
    }
    cur = eng->entry;
    for (layer = eng->max_level; layer > 0; --layer) {
        cur = greedy_closest(eng, query, cur, layer, dist_evals, 0, &dummy_abort);
    }
    res_size = search_layer_bitset(eng, query, cur, ef, mask, dist_evals, 0, &dummy_abort, hops);
    return extract_sorted(eng, res_size, k, out_ids, out_dists);
}

static int merge_two_topk(const int32_t *ids_a, const double *d_a, int n_a, const int32_t *ids_b,
                          const double *d_b, int n_b, int k, int32_t *out_ids, double *out_d) {
    int32_t ids[FA_MAX_HEAP];
    double dist[FA_MAX_HEAP];
    int n = 0;
    int i;
    int take;
    for (i = 0; i < n_a && n < FA_MAX_HEAP; ++i) {
        ids[n] = ids_a[i];
        dist[n] = d_a[i];
        n += 1;
    }
    for (i = 0; i < n_b && n < FA_MAX_HEAP; ++i) {
        int j;
        int seen = 0;
        for (j = 0; j < n; ++j) {
            if (ids[j] == ids_b[i]) {
                seen = 1;
                if (d_b[i] < dist[j]) {
                    dist[j] = d_b[i];
                }
                break;
            }
        }
        if (!seen) {
            ids[n] = ids_b[i];
            dist[n] = d_b[i];
            n += 1;
        }
    }
    for (i = 1; i < n; ++i) {
        int32_t kid = ids[i];
        double kd = dist[i];
        int j = i - 1;
        while (j >= 0 && dist[j] > kd) {
            ids[j + 1] = ids[j];
            dist[j + 1] = dist[j];
            j -= 1;
        }
        ids[j + 1] = kid;
        dist[j + 1] = kd;
    }
    take = n < k ? n : k;
    for (i = 0; i < take; ++i) {
        out_ids[i] = ids[i];
        out_d[i] = dist[i];
    }
    return take;
}

/* cutover_kind: 0 = binary residual, 1 = sq4 residual.
 * last_cutover_code: 0 exact_floor, 1 budget_cutover, 2 graph_completed.
 */
int fa_budget_search(FAEngine *eng, const float *query, const uint8_t *mask, const int32_t *ids, int n_ids,
                     int ef, int k, int dist_budget, int rerank_k, int cutover_kind, int32_t *out_ids,
                     double *out_dists, int64_t *dist_evals, int32_t *hops, int32_t *graph_evals,
                     int32_t *budget_abort_out, int32_t *cutover_code) {
    int cur;
    int dummy_abort = 0;
    int layer;
    int res_size;
    int n_graph;
    int32_t graph_ids[FA_MAX_HEAP];
    double graph_d[FA_MAX_HEAP];
    int n_residual = 0;
    int t;
    int n_scan;
    int32_t scan_ids[FA_MAX_HEAP];
    double scan_d[FA_MAX_HEAP];
    int matching_hits = 0;
    int64_t scan_evals = 0;

    *dist_evals = 0;
    *hops = 0;
    *graph_evals = 0;
    *budget_abort_out = 0;
    *cutover_code = 2;
    if (eng == NULL || n_ids <= 0) {
        return 0;
    }
    bump_visit(eng);
    if (ef < k) {
        ef = k;
    }
    if (ef > FA_MAX_EF) {
        ef = FA_MAX_EF;
    }
    cur = eng->entry;
    for (layer = eng->max_level; layer > 0; --layer) {
        if (dist_budget > 0 && *dist_evals >= dist_budget) {
            dummy_abort = 1;
            break;
        }
        cur = greedy_closest(eng, query, cur, layer, dist_evals, dist_budget, &dummy_abort);
    }
    res_size = 0;
    if (!dummy_abort) {
        res_size = search_layer_bitset(eng, query, cur, ef, mask, dist_evals, dist_budget, &dummy_abort, hops);
    }
    *graph_evals = (int32_t)(*dist_evals);
    *budget_abort_out = dummy_abort;
    n_graph = extract_sorted(eng, res_size, ef, graph_ids, graph_d);
    for (t = 0; t < n_graph; ++t) {
        if (mask[graph_ids[t]]) {
            matching_hits += 1;
        }
    }
    for (t = 0; t < n_ids; ++t) {
        int id = ids[t];
        if (eng->visited[id] != eng->visit_gen) {
            eng->residual_ids[n_residual++] = id;
        }
    }
    if (dummy_abort || *graph_evals >= dist_budget || matching_hits < (k < n_ids ? k : n_ids)) {
        *cutover_code = 1;
    } else {
        *cutover_code = 2;
    }
    if (n_residual <= 0) {
        n_scan = 0;
    } else if (cutover_kind == 1) {
        n_scan = fa_upfront_sq4(eng, query, eng->residual_ids, n_residual, k, rerank_k, scan_ids, scan_d,
                                &scan_evals);
    } else {
        n_scan = fa_upfront_binary(eng, query, eng->residual_ids, n_residual, k, rerank_k, scan_ids, scan_d,
                                   &scan_evals);
    }
    *dist_evals += scan_evals;
    return merge_two_topk(graph_ids, graph_d, n_graph, scan_ids, scan_d, n_scan, k, out_ids, out_dists);
}
