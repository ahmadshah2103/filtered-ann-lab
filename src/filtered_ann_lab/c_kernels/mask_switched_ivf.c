/* v10/v11 MaskSwitched-IVF: cluster-reordered SQ4 FastScan with yield-budgeted
 * probing and a per-cluster density switch between 32-wide FastScan and
 * tzcnt sparse scoring. v11 stores only packed FastScan blocks; sparse lanes
 * unpack from those blocks so the row-major SQ4 copy is gone.
 *
 * Linked into libfiltered_ann_c99.so together with filtered_ann_c99.c.
 */

#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#if defined(__AVX512F__)
#include <immintrin.h>
#define FA_IVF_AVX512 1
#define FA_IVF_AVX2 1
#elif defined(__AVX2__)
#include <immintrin.h>
#define FA_IVF_AVX2 1
#endif
#if defined(__FMA__)
#define FA_IVF_FMA 1
#endif

#define FA_IVF_BLOCK 32
#define FA_IVF_MAX_HEAP 8192
#define FA_IVF_KERNEL_SWITCH 0
#define FA_IVF_KERNEL_FASTSCAN 1
#define FA_IVF_KERNEL_SPARSE 2

typedef struct {
    int n;
    int dim;
    int k_clusters;
    int sq4_stride;
    int n_bit_words;
    int heap_cap;
    const float *vectors;
    float *centroids;
    int32_t *assign;
    int32_t *offsets;
    int32_t *reorder_ids;
    int32_t *orig_to_reord;
    uint8_t *sq4_fs;
    int32_t *cluster_fs_off;
    int n_fs_blocks;
    float *vmin;
    float *scale;
    float *lut;
    uint8_t *lut_u8;
    float lut_u8_scale;
    uint64_t *reord_bits;
    float *cent_dist;
    int32_t *cent_order;
    int32_t *cand_ids;
    float *cand_scores;
    int32_t *rerank_ids;
    uint8_t *fs_scratch;
    int last_nprobe;
    int last_survivors;
    int last_fastscan_clusters;
    int last_sparse_clusters;
    int last_empty_skips;
} FAIvfEngine;

static float ivf_l2sq(const float *a, const float *b, int dim) {
    int d = 0;
    float acc = 0.0f;
#if defined(FA_IVF_AVX512)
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
#elif defined(FA_IVF_AVX2)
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

static int ivf_better_min(double da, int ia, double db, int ib) {
    if (da < db) {
        return 1;
    }
    if (da > db) {
        return 0;
    }
    return ia < ib;
}

static int ivf_better_max(double da, int ia, double db, int ib) {
    if (da > db) {
        return 1;
    }
    if (da < db) {
        return 0;
    }
    return ia > ib;
}

static void ivf_max_sift_up(double *hd, int32_t *hi, int i) {
    while (i > 0) {
        int p = (i - 1) / 2;
        if (!ivf_better_max(hd[i], hi[i], hd[p], hi[p])) {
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

static void ivf_max_sift_down(double *hd, int32_t *hi, int size, int i) {
    for (;;) {
        int left = 2 * i + 1;
        int right = left + 1;
        int best = i;
        if (left < size && ivf_better_max(hd[left], hi[left], hd[best], hi[best])) {
            best = left;
        }
        if (right < size && ivf_better_max(hd[right], hi[right], hd[best], hi[best])) {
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

static int ivf_maxheap_push(double *hd, int32_t *hi, int size, int cap, double dist, int idx) {
    if (size >= cap) {
        return size;
    }
    hd[size] = dist;
    hi[size] = idx;
    ivf_max_sift_up(hd, hi, size);
    return size + 1;
}

static int ivf_maxheap_pop(double *hd, int32_t *hi, int size) {
    size -= 1;
    if (size > 0) {
        hd[0] = hd[size];
        hi[0] = hi[size];
        ivf_max_sift_down(hd, hi, size, 0);
    }
    return size;
}

static uint32_t ivf_rng_next(uint32_t *state) {
    uint32_t x = *state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *state = x ? x : 0x9e3779b9u;
    return *state;
}

int fa_ivf_default_k(int n) {
    int k;
    if (n <= 0) {
        return 1;
    }
    k = (int)(sqrt((double)n) + 0.5);
    if (n >= 50000) {
        if (k < 256) {
            k = 256;
        }
        if (k > 2048) {
            k = 2048;
        }
    } else {
        if (k < 8) {
            k = 8;
        }
        if (k > n / 4 && n / 4 >= 1) {
            k = n / 4;
        }
    }
    if (k > n) {
        k = n;
    }
    if (k < 1) {
        k = 1;
    }
    return k;
}

FAIvfEngine *fa_ivf_create(int n, int dim, int k_clusters) {
    FAIvfEngine *eng;
    int fs_blocks;
    if (n <= 0 || dim <= 0 || k_clusters <= 0) {
        return NULL;
    }
    if (k_clusters > n) {
        k_clusters = n;
    }
    eng = (FAIvfEngine *)calloc(1, sizeof(FAIvfEngine));
    if (eng == NULL) {
        return NULL;
    }
    eng->n = n;
    eng->dim = dim;
    eng->k_clusters = k_clusters;
    eng->sq4_stride = (dim + 1) / 2;
    eng->n_bit_words = (n + 63) / 64;
    eng->heap_cap = FA_IVF_MAX_HEAP;
    fs_blocks = 0;
    {
        int c;
        int avg = (n + k_clusters - 1) / k_clusters;
        (void)avg;
        for (c = 0; c < k_clusters; ++c) {
            fs_blocks += 1;
        }
        fs_blocks += (n + FA_IVF_BLOCK - 1) / FA_IVF_BLOCK;
    }
    eng->n_fs_blocks = fs_blocks;
    eng->centroids = (float *)calloc((size_t)k_clusters * (size_t)dim, sizeof(float));
    eng->assign = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    eng->offsets = (int32_t *)malloc((size_t)(k_clusters + 1) * sizeof(int32_t));
    eng->reorder_ids = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    eng->orig_to_reord = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    eng->sq4_fs = (uint8_t *)calloc((size_t)fs_blocks * (size_t)eng->sq4_stride * FA_IVF_BLOCK,
                                    sizeof(uint8_t));
    eng->cluster_fs_off = (int32_t *)malloc((size_t)(k_clusters + 1) * sizeof(int32_t));
    eng->vmin = (float *)malloc((size_t)dim * sizeof(float));
    eng->scale = (float *)malloc((size_t)dim * sizeof(float));
    eng->lut = (float *)malloc((size_t)dim * 16u * sizeof(float));
    eng->lut_u8 = (uint8_t *)malloc((size_t)dim * 16u);
    eng->reord_bits = (uint64_t *)calloc((size_t)eng->n_bit_words, sizeof(uint64_t));
    eng->cent_dist = (float *)malloc((size_t)k_clusters * sizeof(float));
    eng->cent_order = (int32_t *)malloc((size_t)k_clusters * sizeof(int32_t));
    eng->cand_ids = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    eng->cand_scores = (float *)malloc((size_t)n * sizeof(float));
    eng->rerank_ids = (int32_t *)malloc((size_t)FA_IVF_MAX_HEAP * sizeof(int32_t));
    eng->fs_scratch = (uint8_t *)malloc((size_t)eng->sq4_stride * FA_IVF_BLOCK);
    if (eng->centroids == NULL || eng->assign == NULL || eng->offsets == NULL ||
        eng->reorder_ids == NULL || eng->orig_to_reord == NULL ||
        eng->sq4_fs == NULL || eng->cluster_fs_off == NULL || eng->vmin == NULL ||
        eng->scale == NULL || eng->lut == NULL || eng->lut_u8 == NULL || eng->reord_bits == NULL ||
        eng->cent_dist == NULL || eng->cent_order == NULL || eng->cand_ids == NULL ||
        eng->cand_scores == NULL || eng->rerank_ids == NULL || eng->fs_scratch == NULL) {
        return eng;
    }
    return eng;
}

void fa_ivf_free(FAIvfEngine *eng) {
    if (eng == NULL) {
        return;
    }
    free(eng->centroids);
    free(eng->assign);
    free(eng->offsets);
    free(eng->reorder_ids);
    free(eng->orig_to_reord);
    free(eng->sq4_fs);
    free(eng->cluster_fs_off);
    free(eng->vmin);
    free(eng->scale);
    free(eng->lut);
    free(eng->lut_u8);
    free(eng->reord_bits);
    free(eng->cent_dist);
    free(eng->cent_order);
    free(eng->cand_ids);
    free(eng->cand_scores);
    free(eng->rerank_ids);
    free(eng->fs_scratch);
    free(eng);
}

void fa_ivf_set_vectors(FAIvfEngine *eng, const float *vectors) {
    if (eng != NULL) {
        eng->vectors = vectors;
    }
}

static float ivf_dot(const float *a, const float *b, int dim) {
    int d = 0;
    float acc = 0.0f;
#if defined(FA_IVF_AVX2)
    {
        __m256 vacc = _mm256_setzero_ps();
        for (; d + 8 <= dim; d += 8) {
#if defined(FA_IVF_FMA)
            vacc = _mm256_fmadd_ps(_mm256_loadu_ps(a + d), _mm256_loadu_ps(b + d), vacc);
#else
            vacc = _mm256_add_ps(vacc, _mm256_mul_ps(_mm256_loadu_ps(a + d), _mm256_loadu_ps(b + d)));
#endif
        }
        {
            float tmp[8];
            _mm256_storeu_ps(tmp, vacc);
            acc = tmp[0] + tmp[1] + tmp[2] + tmp[3] + tmp[4] + tmp[5] + tmp[6] + tmp[7];
        }
    }
#endif
    for (; d < dim; ++d) {
        acc += a[d] * b[d];
    }
    return acc;
}

static void ivf_assign_all(FAIvfEngine *eng, const float *vectors, int n_use) {
    int i;
    int c;
    int k = eng->k_clusters;
    int dim = eng->dim;
    float *cnorm = (float *)malloc((size_t)k * sizeof(float));
    if (cnorm == NULL) {
        return;
    }
    for (c = 0; c < k; ++c) {
        cnorm[c] = ivf_dot(eng->centroids + (size_t)c * (size_t)dim,
                           eng->centroids + (size_t)c * (size_t)dim, dim);
    }
    for (i = 0; i < n_use; ++i) {
        const float *row = vectors + (size_t)i * (size_t)dim;
        float xn = ivf_dot(row, row, dim);
        int best = 0;
        float best_d = xn + cnorm[0] - 2.0f * ivf_dot(row, eng->centroids, dim);
        for (c = 1; c < k; ++c) {
            float d = xn + cnorm[c] -
                      2.0f * ivf_dot(row, eng->centroids + (size_t)c * (size_t)dim, dim);
            if (d < best_d) {
                best_d = d;
                best = c;
            }
        }
        eng->assign[i] = best;
    }
    free(cnorm);
}

static void ivf_kmeans(FAIvfEngine *eng, const float *vectors, int seed, int n_iter, int sample_n) {
    int n = eng->n;
    int dim = eng->dim;
    int k = eng->k_clusters;
    int i;
    int it;
    uint32_t rng = (uint32_t)(seed * 747796405u + 2891336453u);
    float *sums;
    int32_t *counts;
    int32_t *sample_ids;
    int n_sample;
    if (n_iter < 1) {
        n_iter = 1;
    }
    n_sample = sample_n;
    if (n_sample <= 0 || n_sample > n) {
        n_sample = n;
    }
    if (n_sample < k) {
        n_sample = k;
    }
    sums = (float *)calloc((size_t)k * (size_t)dim, sizeof(float));
    counts = (int32_t *)calloc((size_t)k, sizeof(int32_t));
    sample_ids = (int32_t *)malloc((size_t)n * sizeof(int32_t));
    if (sums == NULL || counts == NULL || sample_ids == NULL) {
        free(sums);
        free(counts);
        free(sample_ids);
        return;
    }
    for (i = 0; i < n; ++i) {
        sample_ids[i] = i;
    }
    if (n_sample < n) {
        for (i = 0; i < n_sample; ++i) {
            int j = i + (int)(ivf_rng_next(&rng) % (uint32_t)(n - i));
            int32_t tmp = sample_ids[i];
            sample_ids[i] = sample_ids[j];
            sample_ids[j] = tmp;
        }
    }
    for (i = 0; i < k; ++i) {
        int src = sample_ids[i % n_sample];
        memcpy(eng->centroids + (size_t)i * (size_t)dim, vectors + (size_t)src * (size_t)dim,
               (size_t)dim * sizeof(float));
    }
    for (it = 0; it < n_iter; ++it) {
        memset(sums, 0, (size_t)k * (size_t)dim * sizeof(float));
        memset(counts, 0, (size_t)k * sizeof(int32_t));
        for (i = 0; i < n_sample; ++i) {
            int id = sample_ids[i];
            int c;
            int best = 0;
            float best_d =
                ivf_l2sq(vectors + (size_t)id * (size_t)dim, eng->centroids, dim);
            const float *row = vectors + (size_t)id * (size_t)dim;
            int d;
            for (c = 1; c < k; ++c) {
                float dist = ivf_l2sq(row, eng->centroids + (size_t)c * (size_t)dim, dim);
                if (dist < best_d) {
                    best_d = dist;
                    best = c;
                }
            }
            counts[best] += 1;
            for (d = 0; d < dim; ++d) {
                sums[(size_t)best * (size_t)dim + (size_t)d] += row[d];
            }
        }
        for (i = 0; i < k; ++i) {
            int d;
            if (counts[i] <= 0) {
                int src = sample_ids[(int)(ivf_rng_next(&rng) % (uint32_t)n_sample)];
                memcpy(eng->centroids + (size_t)i * (size_t)dim,
                       vectors + (size_t)src * (size_t)dim, (size_t)dim * sizeof(float));
                continue;
            }
            for (d = 0; d < dim; ++d) {
                eng->centroids[(size_t)i * (size_t)dim + (size_t)d] =
                    sums[(size_t)i * (size_t)dim + (size_t)d] / (float)counts[i];
            }
        }
    }
    ivf_assign_all(eng, vectors, n);
    free(sums);
    free(counts);
    free(sample_ids);
}

static void ivf_compute_sq4_params(FAIvfEngine *eng) {
    int d;
    int i;
    const float *vectors = eng->vectors;
    int dim = eng->dim;
    int n = eng->n;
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
        eng->vmin[d] = mn;
        eng->scale[d] = (mx - mn) > 1.0e-8f ? (mx - mn) : 1.0e-8f;
    }
}

static void ivf_pack_sq4_row(const FAIvfEngine *eng, const float *row, uint8_t *dst) {
    int b;
    for (b = 0; b < eng->sq4_stride; ++b) {
        int d0 = 2 * b;
        int d1 = d0 + 1;
        int c0;
        int c1 = 0;
        float q0 = (row[d0] - eng->vmin[d0]) / eng->scale[d0] * 15.0f;
        if (q0 < 0.0f) {
            q0 = 0.0f;
        }
        if (q0 > 15.0f) {
            q0 = 15.0f;
        }
        c0 = (int)(q0 + 0.5f);
        if (d1 < eng->dim) {
            float q1 = (row[d1] - eng->vmin[d1]) / eng->scale[d1] * 15.0f;
            if (q1 < 0.0f) {
                q1 = 0.0f;
            }
            if (q1 > 15.0f) {
                q1 = 15.0f;
            }
            c1 = (int)(q1 + 0.5f);
        }
        dst[b] = (uint8_t)((c0 & 15) | ((c1 & 15) << 4));
    }
}

static void ivf_reorder_and_pack(FAIvfEngine *eng) {
    int k = eng->k_clusters;
    int n = eng->n;
    int i;
    int c;
    int cursor;
    int fs_cursor = 0;
    int32_t *counts = (int32_t *)calloc((size_t)k, sizeof(int32_t));
    if (counts == NULL) {
        return;
    }
    for (i = 0; i < n; ++i) {
        int cid = eng->assign[i];
        if (cid < 0 || cid >= k) {
            cid = 0;
            eng->assign[i] = 0;
        }
        counts[cid] += 1;
    }
    eng->offsets[0] = 0;
    for (c = 0; c < k; ++c) {
        eng->offsets[c + 1] = eng->offsets[c] + counts[c];
        counts[c] = eng->offsets[c];
    }
    for (i = 0; i < n; ++i) {
        int cid = eng->assign[i];
        int pos = counts[cid]++;
        eng->reorder_ids[pos] = i;
        eng->orig_to_reord[i] = pos;
    }
    ivf_compute_sq4_params(eng);
    memset(eng->sq4_fs, 0,
           (size_t)eng->n_fs_blocks * (size_t)eng->sq4_stride * FA_IVF_BLOCK);
    eng->cluster_fs_off[0] = 0;
    {
        uint8_t *row = (uint8_t *)malloc((size_t)eng->sq4_stride);
        if (row == NULL) {
            free(counts);
            return;
        }
        for (c = 0; c < k; ++c) {
            int begin = eng->offsets[c];
            int end = eng->offsets[c + 1];
            int m = end - begin;
            int n_blocks = (m + FA_IVF_BLOCK - 1) / FA_IVF_BLOCK;
            int b;
            eng->cluster_fs_off[c] = fs_cursor;
            for (b = 0; b < n_blocks; ++b) {
                int lane;
                uint8_t *dst =
                    eng->sq4_fs + ((size_t)fs_cursor * (size_t)eng->sq4_stride) * FA_IVF_BLOCK;
                for (lane = 0; lane < FA_IVF_BLOCK; ++lane) {
                    int pos = begin + b * FA_IVF_BLOCK + lane;
                    int orig;
                    int p;
                    if (pos >= end) {
                        break;
                    }
                    orig = eng->reorder_ids[pos];
                    ivf_pack_sq4_row(eng, eng->vectors + (size_t)orig * (size_t)eng->dim, row);
                    for (p = 0; p < eng->sq4_stride; ++p) {
                        dst[(size_t)p * FA_IVF_BLOCK + (size_t)lane] = row[p];
                    }
                }
                fs_cursor += 1;
            }
        }
        free(row);
    }
    eng->cluster_fs_off[k] = fs_cursor;
    (void)cursor;
    free(counts);
}

int fa_ivf_build(FAIvfEngine *eng, const float *vectors, int seed, int n_iter, int sample_n) {
    if (eng == NULL || vectors == NULL) {
        return -1;
    }
    eng->vectors = vectors;
    ivf_kmeans(eng, vectors, seed, n_iter, sample_n);
    ivf_reorder_and_pack(eng);
    return 0;
}

int fa_ivf_k_clusters(const FAIvfEngine *eng) { return eng == NULL ? 0 : eng->k_clusters; }

int fa_ivf_copy_offsets(const FAIvfEngine *eng, int32_t *out) {
    if (eng == NULL || out == NULL) {
        return -1;
    }
    memcpy(out, eng->offsets, (size_t)(eng->k_clusters + 1) * sizeof(int32_t));
    return eng->k_clusters + 1;
}

int fa_ivf_copy_reorder(const FAIvfEngine *eng, int32_t *out) {
    if (eng == NULL || out == NULL) {
        return -1;
    }
    memcpy(out, eng->reorder_ids, (size_t)eng->n * sizeof(int32_t));
    return eng->n;
}

int fa_ivf_copy_centroids(const FAIvfEngine *eng, float *out) {
    if (eng == NULL || out == NULL) {
        return -1;
    }
    memcpy(out, eng->centroids, (size_t)eng->k_clusters * (size_t)eng->dim * sizeof(float));
    return eng->k_clusters;
}

static const uint8_t *ivf_fs_lane(const FAIvfEngine *eng, int reord_pos, int *lane_out) {
    int orig = eng->reorder_ids[reord_pos];
    int cluster = eng->assign[orig];
    int begin;
    int local;
    int block;
    int lane;
    if (cluster < 0 || cluster >= eng->k_clusters) {
        cluster = 0;
    }
    begin = eng->offsets[cluster];
    local = reord_pos - begin;
    if (local < 0) {
        local = 0;
    }
    block = local / FA_IVF_BLOCK;
    lane = local % FA_IVF_BLOCK;
    if (lane_out != NULL) {
        *lane_out = lane;
    }
    return eng->sq4_fs +
           ((size_t)(eng->cluster_fs_off[cluster] + block) * (size_t)eng->sq4_stride) * FA_IVF_BLOCK;
}

int fa_ivf_copy_sq4(const FAIvfEngine *eng, uint8_t *out) {
    int i;
    int nbytes;
    if (eng == NULL || out == NULL || eng->sq4_fs == NULL) {
        return -1;
    }
    nbytes = eng->n * eng->sq4_stride;
    for (i = 0; i < eng->n; ++i) {
        int lane = 0;
        int p;
        const uint8_t *codes = ivf_fs_lane(eng, i, &lane);
        uint8_t *row = out + (size_t)i * (size_t)eng->sq4_stride;
        for (p = 0; p < eng->sq4_stride; ++p) {
            row[p] = codes[(size_t)p * FA_IVF_BLOCK + (size_t)lane];
        }
    }
    return nbytes;
}

int fa_ivf_fs_nbytes(const FAIvfEngine *eng) {
    if (eng == NULL) {
        return 0;
    }
    return eng->cluster_fs_off[eng->k_clusters] * eng->sq4_stride * FA_IVF_BLOCK;
}

int fa_ivf_copy_fs(const FAIvfEngine *eng, uint8_t *out) {
    int nbytes = fa_ivf_fs_nbytes(eng);
    if (eng == NULL || out == NULL || nbytes < 0) {
        return -1;
    }
    memcpy(out, eng->sq4_fs, (size_t)nbytes);
    return nbytes;
}

int fa_ivf_last_nprobe(const FAIvfEngine *eng) { return eng == NULL ? 0 : eng->last_nprobe; }
int fa_ivf_last_survivors(const FAIvfEngine *eng) { return eng == NULL ? 0 : eng->last_survivors; }
int fa_ivf_last_fastscan_clusters(const FAIvfEngine *eng) {
    return eng == NULL ? 0 : eng->last_fastscan_clusters;
}
int fa_ivf_last_sparse_clusters(const FAIvfEngine *eng) {
    return eng == NULL ? 0 : eng->last_sparse_clusters;
}
int fa_ivf_last_empty_skips(const FAIvfEngine *eng) {
    return eng == NULL ? 0 : eng->last_empty_skips;
}

static int ivf_popcount_slice(const uint64_t *bits, int begin, int end) {
    int count = 0;
    int pos = begin;
    if (end <= begin) {
        return 0;
    }
    while (pos < end && (pos & 63) != 0) {
        if ((bits[pos >> 6] >> (pos & 63)) & 1ull) {
            count += 1;
        }
        pos += 1;
    }
    while (pos + 64 <= end) {
        count += __builtin_popcountll(bits[pos >> 6]);
        pos += 64;
    }
    while (pos < end) {
        if ((bits[pos >> 6] >> (pos & 63)) & 1ull) {
            count += 1;
        }
        pos += 1;
    }
    return count;
}

int fa_ivf_cluster_popcount(FAIvfEngine *eng, const uint8_t *orig_mask, int cluster) {
    int i;
    int begin;
    int end;
    if (eng == NULL || orig_mask == NULL || cluster < 0 || cluster >= eng->k_clusters) {
        return -1;
    }
    memset(eng->reord_bits, 0, (size_t)eng->n_bit_words * sizeof(uint64_t));
    for (i = 0; i < eng->n; ++i) {
        if (orig_mask[i]) {
            int pos = eng->orig_to_reord[i];
            eng->reord_bits[pos >> 6] |= (uint64_t)1 << (pos & 63);
        }
    }
    begin = eng->offsets[cluster];
    end = eng->offsets[cluster + 1];
    return ivf_popcount_slice(eng->reord_bits, begin, end);
}

static void ivf_build_luts(FAIvfEngine *eng, const float *query) {
    int d;
    int i;
    int nlut;
    float mx = 0.0f;
    for (d = 0; d < eng->dim; ++d) {
        int c;
        float inv = eng->scale[d] / 15.0f;
        for (c = 0; c < 16; ++c) {
            float recon = eng->vmin[d] + inv * (float)c;
            float diff = query[d] - recon;
            eng->lut[d * 16 + c] = diff * diff;
        }
    }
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

static float ivf_sq4_one(const FAIvfEngine *eng, int reord_pos) {
    /* Unpack one FastScan lane so sparse tzcnt scoring shares the packed SQ4 store. */
    uint32_t acc = 0;
    int b;
    int lane = 0;
    const uint8_t *codes = ivf_fs_lane(eng, reord_pos, &lane);
    for (b = 0; b < eng->sq4_stride; ++b) {
        uint8_t byte = codes[(size_t)b * FA_IVF_BLOCK + (size_t)lane];
        int d0 = 2 * b;
        int d1 = d0 + 1;
        acc += (uint32_t)eng->lut_u8[d0 * 16 + (byte & 15)];
        if (d1 < eng->dim) {
            acc += (uint32_t)eng->lut_u8[d1 * 16 + ((byte >> 4) & 15)];
        }
    }
    return (float)acc;
}

static void ivf_fastscan_block_scalar(const uint8_t *codes, const uint8_t *lut_u8, int dim,
                                      int n_pairs, uint32_t *out32) {
    int v;
    for (v = 0; v < FA_IVF_BLOCK; ++v) {
        uint32_t acc = 0;
        int p;
        for (p = 0; p < n_pairs; ++p) {
            uint8_t byte = codes[(size_t)p * FA_IVF_BLOCK + (size_t)v];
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

#if defined(FA_IVF_AVX2)
static void ivf_fastscan_flush_u16(__m256i acc, __m256i *sum_lo, __m256i *sum_hi) {
    *sum_lo = _mm256_add_epi32(*sum_lo, _mm256_cvtepu16_epi32(_mm256_castsi256_si128(acc)));
    *sum_hi = _mm256_add_epi32(*sum_hi, _mm256_cvtepu16_epi32(_mm256_extracti128_si256(acc, 1)));
}

static void ivf_fastscan_block_avx2(const uint8_t *codes, const uint8_t *lut_u8, int dim, int n_pairs,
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
        __m256i packed = _mm256_loadu_si256((const __m256i *)(codes + (size_t)p * FA_IVF_BLOCK));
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
            ivf_fastscan_flush_u16(acc0, &sum0_lo, &sum0_hi);
            ivf_fastscan_flush_u16(acc1, &sum1_lo, &sum1_hi);
            acc0 = _mm256_setzero_si256();
            acc1 = _mm256_setzero_si256();
            since_flush = 0;
        }
    }
    if (since_flush > 0) {
        ivf_fastscan_flush_u16(acc0, &sum0_lo, &sum0_hi);
        ivf_fastscan_flush_u16(acc1, &sum1_lo, &sum1_hi);
    }
    _mm256_storeu_si256((__m256i *)(tmp + 0), sum0_lo);
    _mm256_storeu_si256((__m256i *)(tmp + 8), sum0_hi);
    _mm256_storeu_si256((__m256i *)(tmp + 16), sum1_lo);
    _mm256_storeu_si256((__m256i *)(tmp + 24), sum1_hi);
    memcpy(out32, tmp, sizeof(tmp));
}
#endif

static void ivf_fastscan_block(const uint8_t *codes, const uint8_t *lut_u8, int dim, int n_pairs,
                               uint32_t *out32) {
#if defined(FA_IVF_AVX2)
    ivf_fastscan_block_avx2(codes, lut_u8, dim, n_pairs, out32);
#else
    ivf_fastscan_block_scalar(codes, lut_u8, dim, n_pairs, out32);
#endif
}

static void ivf_rank_centroids(FAIvfEngine *eng, const float *query) {
    int c;
    int i;
    for (c = 0; c < eng->k_clusters; ++c) {
        eng->cent_dist[c] =
            ivf_l2sq(query, eng->centroids + (size_t)c * (size_t)eng->dim, eng->dim);
        eng->cent_order[c] = c;
    }
    for (i = 1; i < eng->k_clusters; ++i) {
        int key = eng->cent_order[i];
        float kd = eng->cent_dist[key];
        int j = i - 1;
        while (j >= 0 && eng->cent_dist[eng->cent_order[j]] > kd) {
            eng->cent_order[j + 1] = eng->cent_order[j];
            j -= 1;
        }
        eng->cent_order[j + 1] = key;
    }
}

static void ivf_fill_reord_bits(FAIvfEngine *eng, const int32_t *ids, int n_ids) {
    int t;
    memset(eng->reord_bits, 0, (size_t)eng->n_bit_words * sizeof(uint64_t));
    for (t = 0; t < n_ids; ++t) {
        int id = ids[t];
        int pos;
        if (id < 0 || id >= eng->n) {
            continue;
        }
        pos = eng->orig_to_reord[id];
        eng->reord_bits[pos >> 6] |= (uint64_t)1 << (pos & 63);
    }
}

static int ivf_bit_is_set(const uint64_t *bits, int pos) {
    return (int)((bits[pos >> 6] >> (pos & 63)) & 1ull);
}

static int ivf_push_cand(FAIvfEngine *eng, int n_cand, int orig_id, float score) {
    if (n_cand >= eng->n) {
        return n_cand;
    }
    eng->cand_ids[n_cand] = orig_id;
    eng->cand_scores[n_cand] = score;
    return n_cand + 1;
}

static int ivf_scan_cluster_sparse(FAIvfEngine *eng, int cluster, int n_cand) {
    int begin = eng->offsets[cluster];
    int end = eng->offsets[cluster + 1];
    int pos = begin;
    while (pos < end) {
        int word_i = pos >> 6;
        int bit0 = pos & 63;
        uint64_t word = eng->reord_bits[word_i] >> bit0;
        int remain = 64 - bit0;
        if (pos + remain > end) {
            int keep = end - pos;
            if (keep < 64) {
                word &= (keep == 64) ? ~0ull : ((1ull << keep) - 1ull);
            }
            remain = keep;
        }
        while (word) {
            int tz = __builtin_ctzll(word);
            int hit = pos + tz;
            int orig = eng->reorder_ids[hit];
            n_cand = ivf_push_cand(eng, n_cand, orig, ivf_sq4_one(eng, hit));
            word &= word - 1ull;
        }
        pos += remain;
    }
    return n_cand;
}

static int ivf_scan_cluster_fastscan(FAIvfEngine *eng, int cluster, int n_cand) {
    int begin = eng->offsets[cluster];
    int end = eng->offsets[cluster + 1];
    int m = end - begin;
    int n_blocks = (m + FA_IVF_BLOCK - 1) / FA_IVF_BLOCK;
    int b;
    uint32_t scores[FA_IVF_BLOCK];
    for (b = 0; b < n_blocks; ++b) {
        int lane;
        int block_begin = begin + b * FA_IVF_BLOCK;
        int occupied = 0;
        const uint8_t *codes;
        for (lane = 0; lane < FA_IVF_BLOCK; ++lane) {
            int pos = block_begin + lane;
            if (pos < end && ivf_bit_is_set(eng->reord_bits, pos)) {
                occupied = 1;
                break;
            }
        }
        if (!occupied) {
            continue;
        }
        codes = eng->sq4_fs +
                ((size_t)(eng->cluster_fs_off[cluster] + b) * (size_t)eng->sq4_stride) * FA_IVF_BLOCK;
        ivf_fastscan_block(codes, eng->lut_u8, eng->dim, eng->sq4_stride, scores);
        for (lane = 0; lane < FA_IVF_BLOCK; ++lane) {
            int pos = block_begin + lane;
            if (pos < end && ivf_bit_is_set(eng->reord_bits, pos)) {
                n_cand = ivf_push_cand(eng, n_cand, eng->reorder_ids[pos], (float)scores[lane]);
            }
        }
    }
    return n_cand;
}

static int ivf_topk_from_cands(FAIvfEngine *eng, int n_cand, int take) {
    double hd[FA_IVF_MAX_HEAP];
    int32_t hi[FA_IVF_MAX_HEAP];
    int size = 0;
    int t;
    if (take > FA_IVF_MAX_HEAP) {
        take = FA_IVF_MAX_HEAP;
    }
    if (take >= n_cand) {
        for (t = 0; t < n_cand; ++t) {
            eng->rerank_ids[t] = eng->cand_ids[t];
        }
        return n_cand;
    }
    for (t = 0; t < n_cand; ++t) {
        double s = (double)eng->cand_scores[t];
        int id = eng->cand_ids[t];
        if (size < take) {
            size = ivf_maxheap_push(hd, hi, size, take, s, id);
        } else if (s < hd[0] || (s == hd[0] && id < hi[0])) {
            size = ivf_maxheap_pop(hd, hi, size);
            size = ivf_maxheap_push(hd, hi, size, take, s, id);
        }
    }
    for (t = 0; t < size; ++t) {
        eng->rerank_ids[t] = hi[t];
    }
    return size;
}

static int ivf_exact_scan(const FAIvfEngine *eng, const float *query, const int32_t *ids, int n_ids,
                          int k, int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    double hd[FA_IVF_MAX_HEAP];
    int32_t hi[FA_IVF_MAX_HEAP];
    int size = 0;
    int t;
    int take = k;
    if (take > n_ids) {
        take = n_ids;
    }
    if (take > FA_IVF_MAX_HEAP) {
        take = FA_IVF_MAX_HEAP;
    }
    *dist_evals = 0;
    for (t = 0; t < n_ids; ++t) {
        int id = ids[t];
        double d;
        if (id < 0 || id >= eng->n) {
            continue;
        }
        d = (double)ivf_l2sq(eng->vectors + (size_t)id * (size_t)eng->dim, query, eng->dim);
        *dist_evals += 1;
        if (size < take) {
            size = ivf_maxheap_push(hd, hi, size, take, d, id);
        } else if (d < hd[0] || (d == hd[0] && id < hi[0])) {
            size = ivf_maxheap_pop(hd, hi, size);
            size = ivf_maxheap_push(hd, hi, size, take, d, id);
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

int fa_ivf_search(FAIvfEngine *eng, const float *query, const int32_t *ids, int n_ids, int k,
                  int rerank_k, int yield_budget, int nprobe, float theta, int kernel_mode,
                  int32_t *out_ids, double *out_dists, int64_t *dist_evals) {
    int n_cand = 0;
    int visited = 0;
    int nonempty = 0;
    int i;
    int take;
    int n_short;
    int yield_mode;
    int64_t extra = 0;
    if (eng == NULL || query == NULL || ids == NULL || n_ids <= 0 || k <= 0) {
        if (dist_evals != NULL) {
            *dist_evals = 0;
        }
        return 0;
    }
    eng->last_nprobe = 0;
    eng->last_survivors = 0;
    eng->last_fastscan_clusters = 0;
    eng->last_sparse_clusters = 0;
    eng->last_empty_skips = 0;
    if (n_ids <= k || n_ids <= 64) {
        return ivf_exact_scan(eng, query, ids, n_ids, k, out_ids, out_dists, dist_evals);
    }
    ivf_fill_reord_bits(eng, ids, n_ids);
    ivf_rank_centroids(eng, query);
    ivf_build_luts(eng, query);
    yield_mode = yield_budget > 0;
    if (yield_budget > 0 && yield_budget < k) {
        yield_budget = k;
    }
    if (nprobe <= 0) {
        nprobe = eng->k_clusters;
    }
    if (nprobe > eng->k_clusters) {
        nprobe = eng->k_clusters;
    }
    if (theta < 0.0f) {
        theta = 0.0f;
    }
    for (i = 0; i < eng->k_clusters; ++i) {
        int cluster = eng->cent_order[i];
        int begin = eng->offsets[cluster];
        int end = eng->offsets[cluster + 1];
        int m = end - begin;
        int kc;
        float sc;
        int use_fastscan;
        visited += 1;
        kc = ivf_popcount_slice(eng->reord_bits, begin, end);
        if (kc <= 0) {
            eng->last_empty_skips += 1;
            if (!yield_mode && visited >= nprobe) {
                break;
            }
            continue;
        }
        nonempty += 1;
        sc = (m > 0) ? ((float)kc / (float)m) : 0.0f;
        if (kernel_mode == FA_IVF_KERNEL_FASTSCAN) {
            use_fastscan = 1;
        } else if (kernel_mode == FA_IVF_KERNEL_SPARSE) {
            use_fastscan = 0;
        } else {
            use_fastscan = (sc >= theta) ? 1 : 0;
        }
        if (use_fastscan) {
            n_cand = ivf_scan_cluster_fastscan(eng, cluster, n_cand);
            eng->last_fastscan_clusters += 1;
        } else {
            n_cand = ivf_scan_cluster_sparse(eng, cluster, n_cand);
            eng->last_sparse_clusters += 1;
        }
        if (yield_mode && n_cand >= yield_budget) {
            break;
        }
        if (!yield_mode && visited >= nprobe) {
            break;
        }
    }
    eng->last_nprobe = nonempty;
    eng->last_survivors = n_cand;
    *dist_evals = n_cand;
    if (n_cand <= 0) {
        return 0;
    }
    take = rerank_k;
    if (take < k) {
        take = k;
    }
    if (take > n_cand) {
        take = n_cand;
    }
    n_short = ivf_topk_from_cands(eng, n_cand, take);
    {
        int n_found =
            ivf_exact_scan(eng, query, eng->rerank_ids, n_short, k, out_ids, out_dists, &extra);
        *dist_evals += extra;
        return n_found;
    }
}

int fa_ivf_score_cluster_kernels(FAIvfEngine *eng, const float *query, const int32_t *ids, int n_ids,
                                 int cluster, float *sparse_scores, float *dense_scores,
                                 int32_t *out_ids, int cap) {
    int n_cand_s = 0;
    int n_cand_d = 0;
    int t;
    int n_keep = 0;
    if (eng == NULL || query == NULL || cluster < 0 || cluster >= eng->k_clusters) {
        return -1;
    }
    ivf_fill_reord_bits(eng, ids, n_ids);
    ivf_build_luts(eng, query);
    n_cand_s = ivf_scan_cluster_sparse(eng, cluster, 0);
    for (t = 0; t < n_cand_s && n_keep < cap; ++t) {
        out_ids[n_keep] = eng->cand_ids[t];
        if (sparse_scores != NULL) {
            sparse_scores[n_keep] = eng->cand_scores[t];
        }
        n_keep += 1;
    }
    n_cand_d = ivf_scan_cluster_fastscan(eng, cluster, 0);
    if (n_cand_d != n_keep) {
        return -2;
    }
    for (t = 0; t < n_keep; ++t) {
        int u;
        int found = 0;
        for (u = 0; u < n_cand_d; ++u) {
            if (eng->cand_ids[u] == out_ids[t]) {
                if (dense_scores != NULL) {
                    dense_scores[t] = eng->cand_scores[u];
                }
                found = 1;
                break;
            }
        }
        if (!found) {
            return -3;
        }
    }
    return n_keep;
}

int fa_ivf_index_nbytes(const FAIvfEngine *eng) {
    if (eng == NULL) {
        return 0;
    }
    return (int)(eng->centroids ? (size_t)eng->k_clusters * (size_t)eng->dim * sizeof(float) : 0) +
           (int)((size_t)eng->n * sizeof(int32_t) * 3) +
           (int)((size_t)(eng->k_clusters + 1) * sizeof(int32_t) * 2) +
           (int)((size_t)eng->n_fs_blocks * (size_t)eng->sq4_stride * FA_IVF_BLOCK) +
           (int)((size_t)eng->dim * sizeof(float) * 2);
}
