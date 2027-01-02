# filtered-ann-lab research log

Chronological record of hypotheses, measured outcomes, and falsified ideas. Live numbers come from the committed benchmark reports and PRs.

## v1 — `48cf0726` (PR #1)

**Hypothesis.** AdaptiveBridgeHNSW can beat graph baselines on general predicates by combining a Roaring predicate index, an exact SIMD cardinality floor, Wald-SPRT local-selectivity cutover, and geometry-only cluster bridges, evaluated on 50K×128d equality/range/compound workloads.

**Measured outcomes.** On the adversarial 0.5%–10% band, AdaptiveBridgeHNSW reached Recall@10 **0.914–0.952**, versus ACORN1 **0.527–0.558**, BitsetHNSW **0.653–0.697**, and PostFilterHNSW **0.162–0.223**. RAM stayed at **1.059×** without the overlay and **1.101×** with `+Bridges`.

**Falsified / diagnosed.**
- Geometry-only `+Bridges` was recall-neutral (`+0.001` Recall@10).
- Base HNSW was under-built (`efConstruction=64`, `efSearch=64`).
- There was no hard work-budget invariant; one 5% cell burned **10,471** distance evaluations.

## v2 — `c13b7abc` (PR #2)

**Hypothesis.** A properly built shared graph (`M=16`, `efConstruction=200`, `efSearch=100`), a hard `dist_evals <= alpha * |A|` invariant, RACORN-1 bridges, and CostBoundedAdaptiveHNSW with optional EMA pruned-edge recovery can hold high recall on 50K×384d while staying near ExactSIMD / BitsetHNSW latency.

**Measured outcomes.** Unfiltered Recall@10 = **1.000**. CostBoundedAdaptiveHNSW reached Recall@10 **1.000** in all 72 cells, with macro p50 **2.101 ms** versus ExactSIMD **3.636 ms** and BitsetHNSW **8.331 ms**, mean dist evals **2,931.9**, and RAM **1.059×**.

**Falsified / diagnosed.**
- `+EMA` pruned-edge recovery was recall-neutral at **1.089×** RAM.
- Timing was unfair: ExactSIMD used a pre-materialized match array, while CostBounded paid runtime Roaring evaluation.
- `alpha=1.0` still allowed a long desert walk; several adversarial 25% cells cut over on the work budget only after graph work approached `|A|`.
- The clustered dataset was too easy: unfiltered HNSW Recall@10 saturated at **1.000**.

## v3 — `8889d03f` (PR #3)

**Hypothesis.** Fair end-to-end predicate timing, Q=50, a `hard_intrinsic` stress dataset, stratified multi-entry teleportation, hardware-calibrated residual-budget cutover with `A \ visited` deduplication, and a 1-bit quantized cutover sidecar (`<= 1.15×` RAM) can keep Recall@10 `>= 0.98` while beating FP32 ExactSIMD on adversarial 10%–25% latency.

**Measured outcomes.** Live suite: N=50,000, D=384, Q=50, wall **376.80s**. Fair timing charges every method for runtime Roaring evaluation.

- `clustered` unfiltered Recall@10 = **0.994**; `hard_intrinsic` unfiltered Recall@10 = **0.968**.
- QuantCutover grid-mean Recall@10 = **1.000** on both datasets; RAM **1.130×** graph / **1.040×** graph+FP32; sidecar **2.4 MB** 1-bit codes. 1-bit + top-`4k` FP32 rerank was sufficient, so SQ4/SQ8 was not required.
- Clustered QuantCutover macro p50/p99 = **2.643 / 3.181 ms** vs ExactSIMD **4.722 / 6.402 ms**.
- Hard QuantCutover macro p50/p99 = **2.584 / 2.993 ms** vs ExactSIMD **4.901 / 6.620 ms**.
- Adversarial 10%–25%: QuantCutover slower than ExactSIMD p50 in **0/6** cells on both datasets. Example clustered equality adversarial 10% / 25%: QuantCutover **3.573 / 9.251 ms** vs ExactSIMD **4.377 / 9.954 ms**.
- Hardware calibration: `r_hw ≈ 0.40–0.43`, `alpha_lat = 0.50` after clamping, ~10 ms.

**Falsified / diagnosed.**
- `+Teleport` without the quantized sidecar restores Recall@10 = 1.000 via `A \ visited` residual fill, but loses all 6 adversarial 10%–25% cells to ExactSIMD because the residual scan is still FP32.
- The literature prior that graph evals are 3–8× slower than SIMD did not hold on this CPU: measured `r_hw < 1` because the batched numba graph kernel beat gathered FP32 SIMD. `alpha_lat` therefore clamped to 0.50 rather than dropping to ~0.05.
- Graph completion alone is not exact on `hard_intrinsic` 25%–50% cells (v2 recall fell to 0.968–0.978). Residual fill is required for the 0.98 recall floor.
- Live wall time **376.80s** missed the `< 5 minute` target. Two ~86s HNSW builds, even in parallel, plus the Q=50 dual-dataset grid dominate the remainder.

## v4 — `dd29d95` (PR #4)

**Hypothesis.** Lazy Anchor-Atlas teleportation can erase v3's ~0.6 ms p50 tax versus v2 on easy/uncorrelated queries while keeping Recall@10 `>= 0.995` and adversarial p99 in the v3 band. The same coarse k-means + per-cluster Roaring atlas can also power `BitmapPrunedIVF-RaBitQ`, and SOAR dual assignment can cut anti-correlated `nprobe` by 2–3×.

**Measured outcomes.** Live suite: N=50,000, D=384, Q=50, wall **529.17s**. Fair timing charges every method for runtime Roaring evaluation. Atlas `K=514`, IVF `K=896`.

- `clustered` unfiltered Recall@10 = **0.994**; `hard_intrinsic` unfiltered Recall@10 = **0.968**.
- `AtlasAdaptiveHNSW+QuantCutover` grid-mean Recall@10 = **0.999 / 0.995**; p50 **1.929 / 2.073 ms** versus v2 **1.989 / 1.890 ms** and v3 QuantCutover **2.679 / 2.758 ms**. Clustered p99 **2.964 ms**; hard p99 **3.026 ms**.
- Atlas RAM **908,008 bytes** (**0.027×** graph). Full method **1.157×** graph / **1.048×** graph+FP32. The `<= 1.14×` graph-RAM target was missed because v3 QuantCutover already sits at **1.130×** and the FP32 centroid table is **0.023×**.
- Adversarial 10%–25%: Atlas slower than ExactSIMD p50 in **0/6** cells on both datasets.
- `BitmapPrunedIVF-RaBitQ` Recall@10 = **1.000 / 0.998**; p50 **5.666 / 5.515 ms**; total RAM **85,486,496 / 85,481,728 bytes** (**2.514×** plain HNSW graph, **0.772× / 0.771×** graph+FP32). Mean `nprobe_eff` **35.20 / 34.65**.
- `SOAR-BitmapIVF-RaBitQ` Recall@10 = **1.000 / 0.998**; p50 **7.200 / 6.907 ms**; total RAM **88,815,168 / 88,810,400 bytes** (**2.612×** graph, **0.802×** graph+FP32). Mean `nprobe_eff` **26.76 / 25.52**.

**Falsified / diagnosed.**
- Lazy atlas teleport recovered the v3 p50 tax: easy/uncorrelated queries stay on the v2 HNSW path and never touch the atlas unless Wald-SPRT fires.
- The `<= 1.14×` graph-RAM budget for Atlas+QuantCutover is incompatible with a useful FP32 centroid table on top of the v3 sidecar. Graph+FP32 RAM stayed inside `<= 1.05×` (**1.048×**).
- SOAR reduced mean non-empty probes by about **1.3×** (35.2 → 26.8 clustered; 34.7 → 25.5 hard), not the hoped-for 2–3×, and the dual lists made SOAR slower than primary-only IVF.
- Bitmap-pruned IVF did not beat ExactSIMD or AtlasAdaptiveHNSW on the 25% graph cells of this 50K suite: Voronoi `nprobe` grew to ~230 non-empty clusters and p50 rose to **27–29 ms**.
- On `hard_intrinsic` 50% cells, skipping residual fill after graph completion left Atlas Recall@10 as low as **0.964–0.976** in a few cells; the grid mean still held **0.995**.
- Live wall time **529.17s** includes two HNSW builds plus atlas/IVF/SOAR construction and the 11-method Q=50 dual-dataset grid.

## v5 — `efaf3d30` (PR #5)

**Hypothesis.** With the HNSW graph, 908 KB Anchor Atlas, and 2.4 MB 1-bit QuantCutover sidecar held fixed, Wald-SPRT should beat a naive `W=30` / 5% window on trap recall, latency, false-alarm rate, and time-to-detect. The same Atlas+QuantCutover hybrid should keep a growing speedup versus ExactSIMD as `N` scales from 50K to 200K.

**Measured outcomes.** Live suite wall **986.33s** after adding process-CPU and on-disk storage accounting. Experiment 1: `hard_intrinsic`, N=50,000, D=384, Q=50, `M=16`, `efConstruction=200`, `efSearch=100`, unfiltered Recall@10 **0.968**. Atlas **908,008 bytes**, sidecar **2,400,000 bytes**. Exact-scan floor held at **512** so 10%–25% cells exercise the mid-search trigger. Experiment 2: N=50K/100K/200K, Q=30, `efConstruction=128`. HNSW build wall/CPU: ablation **90.75 / 90.73s**; scaling **73.30 / 73.29s**, **158.04 / 158.02s**, **329.79 / 329.75s**.

- Extreme-trap generator: nearest 500 vectors have **0.00%** local match rate at global selectivity **15%** and **25%**.
- Trap-mean Recall@10: WaldSPRT **0.976**, NaiveWindow **0.975**, BudgetOnly **0.976**, UpfrontOnly **0.455**. Cutover, not the detector brand, is what restores recall.
- Trap detector fire: WaldSPRT **10%**, NaiveWindow **100%**. WaldSPRT's v4 first-window rule (W=24, then stop) usually accepts H0 after a few early passes and falls through to the hard budget. Conditional time-to-detect on the rare Wald fires is **73.7 evals / 1.0 hop**; NaiveWindow fires on every trap query at **304.9 evals / 8.3 hops**.
- Trap p50: WaldSPRT **5.280 ms**, NaiveWindow **5.578 ms**, BudgetOnly **5.128 ms**. Trap CPU p50 is essentially identical to wall p50 (**5.277 / 5.575 / 5.125 ms**). WaldSPRT is slightly faster than NaiveWindow here and is close to BudgetOnly, which is consistent with Wald usually not firing.
- False-alarm uncorrelated cells: UpfrontOnly HNSW succeeded on **70%** / **74%** of queries at 15% / 25%. Mid-search FP cutover (detector or budget) was WaldSPRT **56%**, NaiveWindow **72%**, BudgetOnly **56%**. Detector fire on those uncorrelated queries: WaldSPRT **0%**, NaiveWindow **100%**. NaiveWindow's 5% window is a false-alarm machine on this suite; WaldSPRT's uncorrelated cutovers are the shared budget, not SPRT.
- Scaling unfiltered Recall@10 at `efConstruction=128`: **0.987 / 0.953 / 0.873** at 50K / 100K / 200K. Atlas mean p50 speedup vs ExactSIMD **0.95× → 1.21× → 1.86×**; vs BitsetHNSW **15.28× → 5.90× → 4.06×**. Atlas RAM vs graph **1.158 / 1.151 / 1.144**.
- On-disk serialized Atlas footprint at 50K / 100K / 200K: raw **116,103,864 / 231,818,476 / 462,811,284 bytes** (**1.048 / 1.046 / 1.044×** plain HNSW `graph+FP32`; **1.512 / 1.509 / 1.507×** FP32 vectors). ExactSIMD mean CPU p50 tracks wall p50 on this VM (**3.419 vs 3.422 ms** at 50K), so the measured ExactSIMD path is not showing a multi-thread CPU/wall gap here.

**Honest verdict.** NaiveWindow does **not** match WaldSPRT, and WaldSPRT does **not** beat NaiveWindow on the detection task the ablation was built to test. NaiveWindow is the only policy that actually fires on the extreme trap; WaldSPRT mostly behaves like BudgetOnly. NaiveWindow pays for that detection with a **100%** uncorrelated detector-fire rate. Recall is recovered by QuantCutover/budget either way.

**Falsified / diagnosed.**
- The claim that Wald-SPRT is necessary for trap recall is false on this suite: BudgetOnly matches WaldSPRT Recall@10 **0.976**.
- The claim that NaiveWindow matches WaldSPRT is false: detector fire, false-alarm behavior, and trap p50 all differ.
- `efConstruction=128` keeps the 200K build at **329.79s**, but unfiltered HNSW Recall@10 falls to **0.873**. The scaling curve is therefore a practical CPU measurement, not a recall-matched graph.
- Atlas vs ExactSIMD speedup grows with N, but 1% cells stay slower than ExactSIMD once `|A|` exceeds the 512 floor, and 25% BitsetHNSW remains competitive with Atlas p50.
- Full v5 wall **986.33s** missed a 6–8 minute scaling budget because three HNSW builds alone took **73.30 + 158.04 + 329.79s**.
- Process CPU time did not reveal a hidden ExactSIMD multi-thread advantage on this host: CPU ms and wall ms stayed within a few hundredths of a millisecond.

## v6 — Occam BudgetQuantHNSW + public GloVe-100

**Hypothesis.** After v5 showed that Wald-SPRT is unnecessary for trap recall, the remaining hybrid can drop both Wald-SPRT and the 908 KB Anchor Atlas. Pure `BudgetQuantHNSW` (HNSW + Roaring floor + hard `dist_evals <= alpha * |A|` + 1-bit QuantCutover over `A \ visited` + top-`4k` FP32 rerank) should match `AtlasBudgetQuantHNSW` on the full general-predicate suite and remain competitive on a genuine public embedding set.

**Measured outcomes.** Live suite wall **581.41s**. Archive: [`benchmarks/runs/v6_20270101/`](../benchmarks/runs/v6_20270101/). Experiment 1: `hard_intrinsic`, N=50,000, D=384, Q=50, `M=16`, `efConstruction=200`, `efSearch=100`, unfiltered Recall@10 **0.968**, build wall/CPU **85.84 / 85.83s**, exact-scan floor **8500**, `alpha_lat=0.500`. Experiment 2: ann-benchmarks `glove-100-angular` from `https://ann-benchmarks.com/glove-100-angular.hdf5`, SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, file **485,413,888** bytes, source train **1,183,514 × 100d**, deterministic prefix **N=50,000** plus **Q=50** held-out test queries, unit-normalized. Unfiltered Recall@10 on that GloVe subset is **0.772**.

- `hard_intrinsic` grid-mean Recall@10 / p50 / p99 / CPU p50: ExactSIMD **1.000 / 4.260 / 5.735 / 4.255 ms**; BitsetHNSW **0.937 / 29.321 / 33.886 / 29.312 ms**; RACORN1 **0.934 / 10.480 / 12.336 / 10.477 ms**; BudgetQuantHNSW **0.9998 / 2.471 / 2.946 / 2.468 ms**; AtlasBudgetQuantHNSW **0.9998 / 2.423 / 2.821 / 2.421 ms**.
- BudgetQuantHNSW vs AtlasBudgetQuantHNSW on `hard_intrinsic`: Δrecall **0.0000**, Δp50 **0.048 ms**. Atlas extra RAM **908,008** bytes. Sidecar **2,400,000** bytes. BudgetQuantHNSW RAM **1.130×** graph; on-disk raw **115,170,508** bytes (**1.039×** plain HNSW, **1.500×** FP32).
- BudgetQuantHNSW `hard_intrinsic`: **0/72** cells below 0.98 recall; ≤ ExactSIMD p50 in **30/72** cells; ≤ BitsetHNSW p50 in **56/72** cells; adversarial 10%–25% slower than ExactSIMD p50 in **0/6** cells. Every 25% and 50% cell beat ExactSIMD p50.
- GloVe-100 grid-mean Recall@10 / p50 / p99 / CPU p50: ExactSIMD **1.000 / 1.598 / 1.830 / 1.596 ms**; BitsetHNSW **0.914 / 27.679 / 32.355 / 27.673 ms**; RACORN1 **0.911 / 6.941 / 8.158 / 6.938 ms**; BudgetQuantHNSW **0.998 / 1.418 / 1.654 / 1.416 ms**; AtlasBudgetQuantHNSW **0.998 / 1.446 / 1.659 / 1.444 ms**. Min BudgetQuantHNSW cell recall **0.986**. Atlas extra RAM **324,104** bytes. On-disk raw **56,766,128** bytes (**1.051×** plain HNSW, **2.838×** FP32).
- GloVe BudgetQuantHNSW: **0/72** cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in **0/6** cells. AtlasBudgetQuantHNSW lost **2/6** of those cells.

**Honest verdict.** Dropping Wald-SPRT and the Anchor Atlas does not cost recall or latency on either suite. The hard work budget plus 1-bit residual scan is the Occam champion. The atlas is unused at query time under BudgetOnly and is therefore pure overhead.

**Falsified / diagnosed.**
- The claim that the 908 KB Atlas is required once SPRT is removed is false on this suite: BudgetQuantHNSW matches AtlasBudgetQuantHNSW.
- Low-selectivity cells below the 8500 floor are a few hundredths of a millisecond slower than ExactSIMD because of bind/sidecar setup; grid-mean p50 still wins because 25%–50% cells dominate.
- Default `efSearch=100` under-recalls unfiltered GloVe-100 (**0.772**). Filtered BudgetQuantHNSW still reaches **0.998** via residual fill, which is an exact backstop rather than a graph success.
- Predicate attributes on the public embedding run remain synthetic; only the vectors and queries are real.
- Figures in `docs/figures/` are generated from `benchmarks/runs/` JSON by `scripts/generate_figures.py`.

## v7 — UpfrontQuantExactSIMD killer baseline, QuantGraphBudgetHNSW, 1M probe

**Hypothesis.** `BudgetQuantHNSW` may not be novel if the same 1-bit sidecar is scanned over all of `A` with a top-`4k` FP32 rerank and **zero HNSW** (`UpfrontQuantExactSIMD`). A second hypothesis: walking the HNSW graph with packed 1-bit Hamming (`QuantGraphBudgetHNSW`) can recover a graph advantage because v6 traversal still paid FP32 L2 (~2.47 ms grid-mean at 50K).

**Measured outcomes.** Live suite wall **1821.64s**. Archive: [`benchmarks/runs/v7_20270101/`](../benchmarks/runs/v7_20270101/), git SHA `ad7069320b2055305fc5ab103f5ad4141fe14056`. Hardware: Intel Xeon, 4 cores, 16,780,632,064 bytes RAM reported in metadata. `hard_intrinsic` 50K / 100K / 200K used `Q=50/30/30` and `efConstruction=200/128/128`. GloVe-100 SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`. 1M probe built the packed sidecar and Roaring index only (`hnsw_built=false`). Primary rerank is top-`4k`.

Grid-mean Recall@10 / p50 / p99 / CPU p50:

- 50K: ExactSIMD **1.000 / 4.197 / 5.433 / 4.195 ms**; UpfrontQuantExactSIMD **0.998 / 1.891 / 2.089 / 1.889 ms**; BudgetQuantHNSW **1.000 / 2.327 / 2.621 / 2.325 ms**; QuantGraphBudgetHNSW **0.998 / 2.174 / 2.505 / 2.172 ms**; RACORN1 **0.934 / 10.255 / 12.607 / 10.251 ms**.
- 100K: ExactSIMD **1.000 / 11.546 / 15.096 / 11.542 ms**; UpfrontQuantExactSIMD **0.998 / 3.959 / 4.435 / 3.956 ms**; BudgetQuantHNSW **0.999 / 4.759 / 5.418 / 4.757 ms**; QuantGraphBudgetHNSW **0.998 / 4.553 / 4.920 / 4.545 ms**; RACORN1 **0.889 / 25.426 / 31.907 / 25.416 ms**.
- 200K: ExactSIMD **1.000 / 26.673 / 39.014 / 26.665 ms**; UpfrontQuantExactSIMD **0.995 / 6.369 / 6.902 / 6.366 ms**; BudgetQuantHNSW **0.999 / 7.759 / 8.443 / 7.754 ms**; QuantGraphBudgetHNSW **0.995 / 7.134 / 7.680 / 7.130 ms**; RACORN1 **0.851 / 45.110 / 50.949 / 45.101 ms**.
- GloVe-100: ExactSIMD **1.000 / 1.619 ms**; UpfrontQuantExactSIMD **0.994 / 1.226 ms** (worst cell **0.930**, **10/72** below 0.98); BudgetQuantHNSW **0.998 / 1.444 ms** (**0/72** below 0.98); QuantGraphBudgetHNSW **0.994 / 1.444 ms** (worst **0.932**, **10/72** below 0.98); RACORN1 **0.911 / 7.115 ms**.
- 1M UpfrontQuantExactSIMD equality/uncorrelated: 1% **0.995 / 3.214 / 3.340 / 3.210 ms**; 5% **0.975 / 17.653 / 17.980 / 17.650 ms**; 10% **0.985 / 29.231 / 29.571 / 29.212 ms**; 25% **0.955 / 46.062 / 48.545 / 46.045 ms**. ExactSIMD p50 at those selectivities: **5.578 / 53.757 / 122.335 / 352.939 ms**. Sidecar build **2.03s**. RAM: FP32 **1,536,000,000** + sidecar **48,000,000** + predicate index **38,320,000** = **1,622,320,000** bytes.

Build wall/CPU: 50K HNSW **87.07 / 87.06s**, sidecar **0.24 / 0.24s**; 100K **158.29 / 158.26s**; 200K **354.16 / 354.11s**; GloVe **30.91 / 31.11s**. 50K RAM: graph **34,000,000**, FP32 **76,800,000**, sidecar **2,400,000**. BudgetQuantHNSW and QuantGraphBudgetHNSW share **115,215,360** RAM bytes (**1.130×** graph). UpfrontQuantExactSIMD RAM **81,207,136** bytes (vectors + sidecar + predicate index, no graph). On-disk raw/compressed at 50K: UpfrontQuant **81,168,758 / 74,846,144**; BudgetQuant/QuantGraph **115,170,508 / 79,083,402** (**1.039×** plain HNSW, **1.500×** FP32).

Rerank diagnostic (not the primary comparison): 50K equality/uncorrelated s=0.50 Recall@10 **0.988 / 1.000 / 1.000** at `4k/8k/16k`. GloVe s=0.50 **0.970 / 0.996 / 1.000**. 1M s=0.25 **0.955 / 0.975 / 0.995**.

**Honest verdict.** The reviewer challenge lands. Once `|A|` leaves the exact-scan floor, scanning the packed 1-bit sidecar over `A` beats both graph hybrids on latency at 100K and 200K, and on grid-mean p50 at every scale. Graph “wins” counted on the full 216-cell grid (BudgetQuant **86/216**, QuantGraph **66/216**) are almost entirely floor-path bookkeeping at `s<=5%`. Above the floor: BudgetQuantHNSW **2/18** at 50K (compound 25% cells, both `<0.16 ms`), then **0/27** at 100K and **0/36** at 200K; QuantGraphBudgetHNSW **0/18, 0/27, 0/36**.

`BudgetQuantHNSW` is still the recall champion: **0** cells below 0.98 on all three `hard_intrinsic` scales and on GloVe. Top-`4k` 1-bit ranking is the recall hole: UpfrontQuantExactSIMD and QuantGraphBudgetHNSW miss **3/72** cells at 200K and **10/72** on GloVe. QuantGraphBudgetHNSW does **not** hold `>= 0.98` across the v7 suite, and it does **not** beat UpfrontQuantExactSIMD on above-floor latency. Replacing FP32 traversal with 1-bit traversal did not create a 50K–200K crossover.

Scale crossover: **not observed through N=200K** on graph-path cells. At 1M, UpfrontQuantExactSIMD 25% p50 is **46.062 ms** with Recall@10 **0.955** at `4k`. A 1M HNSW was not built, so whether graph traversal eventually wins at 1M is unmeasured. Any future graph claim has to beat that scan **and** hold recall, which `4k` currently does not at 1M 5% and 25%.

**Falsified / diagnosed.**
- The claim that BudgetQuantHNSW is the latency champion once a fair 1-bit scan baseline exists is false on this suite.
- The claim that 1-bit HNSW traversal restores a graph win over UpfrontQuantExactSIMD is false at 50K–200K above the floor.
- The claim that top-`4k` is always enough for Recall@10 `>= 0.98` is false at 200K 50% cells, on GloVe, and at 1M 5%/25%.
- Archive auto-verdict text that names `s=0.005` as the first graph win is a floor-path artifact; the live report and this log use the above-floor split.

## v8 — compiled C99 kernels, UpfrontSQ4ExactSIMD, real 1M crossover

**Hypothesis.** v7 left a Python-vs-C artifact: the 1-bit scan ran in compiled NumPy/Numba while readers could still treat graph traversal as the slower host path. Putting ExactSIMD, 1-bit scan, 4-bit SQ4 scan, BitsetHNSW, BudgetQuantHNSW, and BudgetSQ4HNSW in one `gcc -O3` C99 library should measure the true compiled crossover through a real 1M HNSW. A second hypothesis: asymmetric 4-bit SQ4 + top-`4k` rerank can close the GloVe **0.930** and 1M **0.955** recall holes without a graph.

**Measured outcomes.** Live suite wall **1547.02s**. Archive: [`benchmarks/runs/v8_20270101/`](../benchmarks/runs/v8_20270101/), git SHA `92827bee6005f5d365c4a1d40ea77ddb8bf2d084`. Hardware: Intel Xeon, 4 cores, 16,780,632,064 bytes RAM. C99 library compiled with `gcc -O3 -march=native -shared -fPIC -std=c99` in **<2s**. `hard_intrinsic` 50K / 100K / 200K used `D=384`, `Q=50/30/30`, `efConstruction=200/128/128`. GloVe-100 SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`. 1M used `D=128` because a 1M×384d C99 build would dominate the VM; logged `M=16`, `efC=128`, `efS=100`, `Q=30`. Primary rerank is top-`4k`. Every method paid runtime Roaring evaluation before the C search call.

Grid-mean Recall@10 / min cell / p50 / p99 / CPU p50:

- 50K: ExactSIMD **1.000 / 1.000 / 1.408 / 1.767 / 1.406 ms**; UpfrontQuantExactSIMD **0.998 / 0.982 / 1.400 / 1.566 / 1.398 ms**; UpfrontSQ4ExactSIMD **1.000 / 1.000 / 2.884 / 3.334 / 2.881 ms**; BudgetQuantHNSW **1.000 / 0.996 / 1.513 / 1.701 / 1.511 ms**; BudgetSQ4HNSW **1.000 / 1.000 / 2.864 / 3.393 / 2.862 ms**; BitsetHNSW **0.990 / 0.968 / 5.773 / 6.746 / 5.770 ms**.
- 100K: ExactSIMD **1.000 / 1.000 / 3.438 / 4.050 / 3.435 ms**; UpfrontQuant **0.998 / 0.980 / 3.094 / 3.403 / 3.091 ms**; UpfrontSQ4 **1.000 / 1.000 / 6.179 / 6.946 / 6.175 ms**; BudgetQuant **0.999 / 0.990 / 3.371 / 3.876 / 3.368 ms**; BudgetSQ4 **1.000 / 1.000 / 6.301 / 7.143 / 6.298 ms**; Bitset **0.975 / 0.893 / 12.361 / 14.982 / 12.357 ms**.
- 200K: ExactSIMD **1.000 / 1.000 / 7.329 / 8.212 / 7.326 ms**; UpfrontQuant **0.995 / 0.967 / 5.355 / 5.880 / 5.352 ms**; UpfrontSQ4 **1.000 / 1.000 / 11.499 / 12.276 / 11.496 ms**; BudgetQuant **0.999 / 0.990 / 5.781 / 6.258 / 5.776 ms**; BudgetSQ4 **1.000 / 1.000 / 11.760 / 13.165 / 11.755 ms**; Bitset **0.958 / 0.857 / 23.208 / 26.954 / 23.203 ms**.
- GloVe-100: ExactSIMD **1.000 / 1.000 / 1.080 / 1.330 / 1.079 ms**; UpfrontQuant **0.994 / 0.930 / 1.232 / 1.490 / 1.230 ms** (**8/72** below 0.98); UpfrontSQ4 **1.000 / 1.000 / 1.608 / 1.856 / 1.606 ms**; BudgetQuant **0.999 / 0.990 / 1.309 / 1.470 / 1.307 ms**; BudgetSQ4 **1.000 / 1.000 / 1.630 / 1.883 / 1.628 ms**; Bitset **0.990 / 0.918 / 4.068 / 5.230 / 4.065 ms**.
- 1M `D=128` equality, uncorrelated then adversarial, Recall@10 / p50 ms: 1% uncorr Exact **1.000 / 1.728**, UpfrontQuant **0.987 / 1.998**, UpfrontSQ4 **1.000 / 3.798**, BudgetQuant **0.987 / 2.331**, BudgetSQ4 **1.000 / 4.099**. 5% uncorr **1.000 / 17.062**, **0.923 / 18.963**, **1.000 / 23.594**, **0.960 / 17.433**, **1.000 / 24.623**. 10% uncorr **1.000 / 28.573**, **0.870 / 25.169**, **1.000 / 36.449**, **0.940 / 27.338**, **1.000 / 38.659**. 25% uncorr **1.000 / 50.270**, **0.770 / 39.398**, **1.000 / 60.258**, **0.907 / 43.192**, **1.000 / 65.718**. Adversarial 25%: Exact **1.000 / 66.867**, UpfrontQuant **0.793 / 55.303**, UpfrontSQ4 **1.000 / 75.137**, BudgetQuant **0.933 / 58.265**, BudgetSQ4 **1.000 / 78.235**.

Build wall/CPU: 50K **53.22 / 53.22s**; 100K **86.98 / 86.96s**; 200K **173.42 / 173.39s**; GloVe **18.32 / 18.32s**; 1M **553.98 / 553.89s**. Unfiltered Recall@10: 50K **0.992**, 100K **0.990**, 200K **0.963**, GloVe **0.918**, 1M **0.643**. 50K RAM: graph **34,000,000**, FP32 **76,800,000**, 1-bit **2,400,000**, SQ4 **9,603,072**. 1M RAM: graph **680,000,000**, FP32 **512,000,000**, 1-bit **16,000,000**, SQ4 **64,001,024**. 50K on-disk raw/compressed: UpfrontQuant **81,168,758 / 74,846,144**; BudgetQuant **115,170,508 / 79,277,398** (**1.039×** plain HNSW, **1.500×** FP32); BudgetSQ4 **122,374,062 / 84,155,135**.

**Honest verdict.** Compiled equal footing does **not** create a graph latency crossover over the 1-bit scan. Grid-mean p50 at 50K–200K still belongs to `UpfrontQuantExactSIMD`. Above the exact-scan floor, `BudgetQuantHNSW` beat that scan in **3/89** cells, two of them by **<0.21 ms**. SQ4 **does** fix the recall holes: GloVe min cell **1.000** versus 1-bit **0.930**, and 1M min cell **1.000** versus 1-bit **0.770** at uncorrelated 25%. The cost is latency: SQ4 scans are about **2×** slower than 1-bit scans on `hard_intrinsic` and remain slower than ExactSIMD on GloVe grid-mean.

At 1M, compiled `BudgetQuantHNSW` beat compiled `UpfrontQuantExactSIMD` p50 in **1/8** cells and beat `UpfrontSQ4ExactSIMD` in **8/8** cells only because SQ4 is the slower scan. Once Recall@10 `>= 0.98` is required, no graph method is Pareto-optimal at 1M: ExactSIMD wins 1% cells, UpfrontSQ4ExactSIMD is the fastest recall-holding method at 5%–25%, and 1-bit methods buy latency by missing recall. `BudgetQuantHNSW` itself drops to **0.907** at 1M uncorrelated 25% because residual fill is still top-`4k` 1-bit.

**Falsified / diagnosed.**
- The claim that compiling HNSW in C99 would reveal a hidden graph win over the 1-bit scan is false on this suite through 1M.
- The claim that 4-bit SQ4 cannot repair the GloVe 0.930 and 1M 0.955 holes is false: both SQ4 methods held Recall@10 **1.000** on GloVe and on all eight 1M cells.
- The claim that BudgetQuantHNSW residual fill always holds `>= 0.98` is false at 1M when the residual sidecar is 1-bit and the rerank stays `4k`.
- 1M unfiltered Recall@10 **0.643** at `efSearch=100` shows the C99 graph is under-built for unfiltered search; filtered SQ4 residual fill is what restores recall.

## v9 — AVX2 `vpshufb` UpfrontSQ4FastScan

**Hypothesis.** v8 `UpfrontSQ4ExactSIMD` held min Recall@10 **1.000** on every cell, including GloVe and 1M 25% where 1-bit collapsed to **0.770–0.930**, and only trailed FP32 `ExactSIMD` because the C99 kernel unpacked nibbles scalar-wise. A true AVX2 `_mm256_shuffle_epi8` 16-entry LUT kernel (`UpfrontSQ4FastScan`) should take the overall Pareto crown: **1.000** recall, fastest latency, zero graph build, and `~1.15×` disk.

**Measured outcomes.** Live suite wall **1426.35s**. Archive: [`benchmarks/runs/v9_20270101/`](../benchmarks/runs/v9_20270101/), git SHA `cc4e6d4ddb4b0433ec732724b8473a0f418dd56e`. Hardware: Intel Xeon Processor; host SIMD AVX2 / AVX-512 / FMA / POPCNT. C99 flags `-O3 -march=native -shared -fPIC -std=c99`. Runtime `fa_get_isa_flags()=31` (AVX2, AVX512, FMA, POPCNT, FASTSCAN_AVX2); `fa_fastscan_uses_avx2()=1`. Same protocol as v8: `hard_intrinsic` 50K/100K/200K `D=384`, public GloVe-100 SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, real 1M HNSW `D=128` `M=16` `efC=128` `efS=100`. Compared methods: ExactSIMD, UpfrontQuantExactSIMD, scalar UpfrontSQ4ExactSIMD, UpfrontSQ4FastScan, BudgetQuantHNSW.

Grid-mean Recall@10 / min cell / p50 / p99 / CPU p50:

- 50K: ExactSIMD **1.000 / 1.000 / 1.434 / 1.811 / 1.432 ms**; UpfrontQuant **0.998 / 0.982 / 1.472 / 1.789 / 1.469 ms**; scalar SQ4 **1.000 / 1.000 / 3.126 / 3.838 / 3.124 ms**; FastScan **1.000 / 1.000 / 2.173 / 2.598 / 2.171 ms**; BudgetQuant **1.000 / 0.996 / 1.659 / 2.023 / 1.657 ms**.
- 100K: ExactSIMD **1.000 / 1.000 / 4.153 / 5.006 / 4.150 ms**; UpfrontQuant **0.998 / 0.980 / 3.437 / 4.139 / 3.434 ms**; scalar SQ4 **1.000 / 1.000 / 6.845 / 8.246 / 6.841 ms**; FastScan **1.000 / 1.000 / 4.789 / 5.482 / 4.786 ms**; BudgetQuant **0.999 / 0.990 / 3.803 / 4.330 / 3.800 ms**.
- 200K: ExactSIMD **1.000 / 1.000 / 7.532 / 8.725 / 7.523 ms**; UpfrontQuant **0.995 / 0.967 / 5.336 / 5.851 / 5.333 ms**; scalar SQ4 **1.000 / 1.000 / 11.527 / 12.866 / 11.523 ms**; FastScan **1.000 / 1.000 / 7.842 / 8.297 / 7.839 ms**; BudgetQuant **0.999 / 0.990 / 5.902 / 6.422 / 5.899 ms**.
- GloVe-100: ExactSIMD **1.000 / 1.000 / 1.070 / 1.234 / 1.068 ms**; UpfrontQuant **0.994 / 0.930 / 1.226 / 1.313 / 1.224 ms** (**8/72** below 0.98); scalar SQ4 **1.000 / 1.000 / 1.592 / 1.706 / 1.590 ms**; FastScan **1.000 / 1.000 / 1.370 / 1.472 / 1.369 ms**; BudgetQuant **0.999 / 0.990 / 1.298 / 1.410 / 1.296 ms**.
- 1M `D=128` equality, Recall@10 / p50 ms: uncorrelated 25% Exact **1.000 / 51.402**, 1-bit **0.770 / 39.978**, scalar SQ4 **1.000 / 60.034**, FastScan **1.000 / 47.960**, BudgetQuant **0.907 / 42.107**. Adversarial 25%: Exact **1.000 / 61.502**, FastScan **1.000 / 60.905**. FastScan beat ExactSIMD p50 in **2/8** 1M cells and beat scalar SQ4 in **8/8**.

Build wall/CPU: 50K **58.04 / 58.03s**; 100K **111.81 / 111.76s**; 200K **170.36 / 170.34s**; GloVe **17.89 / 17.89s**; 1M **536.12 / 536.06s**. FastScan sidecar build **0.15 / 0.31 / 0.63 / 0.03 / 1.68s**. 50K RAM FastScan sidecar **9,606,144**. 50K on-disk raw/compressed FastScan **88,375,384 / 79,725,971** (**1.151×** raw FP32).

**Honest verdict.** The SIMD half of the hypothesis holds: AVX2 `vpshufb` FastScan keeps min Recall@10 **1.000** everywhere scalar SQ4 did, and it is faster than the v8 nibble kernel on **208/224** cells. The Pareto-crown half fails. Grid-mean p50 still belongs to ExactSIMD at 50K and GloVe, and to 1-bit at 100K/200K. At 200K the fastest method with min cell `>= 0.98` remains BudgetQuantHNSW. FastScan does win two 1M 25% cells against ExactSIMD while holding recall, which scalar SQ4 never did, but that is a local latency repair, not an overall crown.

**Falsified / diagnosed.**
- The claim that scalar nibble unpacking was the only reason SQ4 trailed ExactSIMD is incomplete: even with AVX2 FastScan, gather/transpose over filtered `A` plus top-`4k` FP32 rerank leaves FastScan behind ExactSIMD on the 50K–200K and GloVe grid means.
- The claim that FastScan takes the overall Pareto crown is false on this suite.
- The claim that SQ4 recall **1.000** depends on the scalar kernel is false: uint8 LUT FastScan matches that recall floor, including GloVe **1.000** and 1M **1.000**.

## v10 — MaskSwitched-IVF: yield-adaptive density-switched IVF-SQ4 FastScan

**Hypothesis.** v9 FastScan repaired scalar SQ4 latency and kept Recall@10 **1.000**, but it still scored filtered `A` as a gather/transpose over 32-wide blocks and did not close the Fast + Novel gap. A graph-free IVF with (a) cluster-reordered contiguous bitmask skips, (b) yield-budgeted probing, (c) per-cluster density-switched FastScan vs `tzcnt` SQ4 scoring, and (d) top-`R` FP32 rerank should beat compiled ExactSIMD by **2×–5×** at 1M / 5%–25% while holding recall `>= 0.98`, with 1M build `< 15s` and disk `~1.16×` FP32.

Prior art verified before the run is in [`docs/prior_art_v10.md`](prior_art_v10.md). IVF² is the VecDB 2025 workshop paper at ICML, not an ICML main-conference paper.

**Measured outcomes.** Live suite wall **1768.30s**. Archive: [`benchmarks/runs/v10_20270101/`](../benchmarks/runs/v10_20270101/), git SHA `a1dc5d3fd7dd145de9ad4f350d82b66b023d06ce`. Hardware: Intel Xeon; ISA flags `31`. Same protocol as v9 plus MaskSwitchedIVF and two ablations. Calibration on this suite set the surviving-candidate budget to `|A|` because smaller caps missed 0.98 recall at 1M.

Grid-mean Recall@10 / min cell / p50 / p95 / CPU p50:

- 50K: ExactSIMD **1.000 / 1.000 / 1.656 / 1.965 / 1.654 ms**; FastScan **1.000 / 1.000 / 2.638 / 2.983 / 2.636 ms**; BudgetQuant **1.000 / 0.996 / 1.810 / 2.018 / 1.808 ms**; MaskSwitchedIVF **1.000 / 1.000 / 2.368 / 2.849 / 2.366 ms**; FixedNprobe **0.764 / 0.256 / 1.458 / 1.716 / 1.456 ms**; AlwaysFastScan **1.000 / 1.000 / 2.282 / 2.650 / 2.279 ms**.
- 100K: ExactSIMD **4.329 ms**; FastScan **5.619**; BudgetQuant **3.976**; MaskSwitchedIVF **5.336**; FixedNprobe recall **0.695**; AlwaysFastScan **5.456**. MaskSwitchedIVF min recall **1.000**.
- 200K: ExactSIMD **7.947 ms**; FastScan **9.470**; BudgetQuant **6.119**; MaskSwitchedIVF **8.840**; FixedNprobe recall **0.693**; AlwaysFastScan **8.504**. MaskSwitchedIVF min recall **1.000**.
- GloVe-100: ExactSIMD **1.151 ms**; FastScan **1.588**; BudgetQuant **1.432**; MaskSwitchedIVF **1.562**; FixedNprobe recall **0.683** (**55/72** below 0.98); AlwaysFastScan **1.511**.
- 1M `D=128` equality, Recall@10 / p50 ms: uncorrelated 25% Exact **1.000 / 54.325**, FastScan **1.000 / 56.012**, BudgetQuant **0.907 / 46.883**, MaskSwitchedIVF **1.000 / 57.003**, FixedNprobe **0.763 / 38.997**, AlwaysFastScan **1.000 / 54.454**. Adversarial 25%: Exact **1.000 / 73.120**, MaskSwitchedIVF **1.000 / 68.285**. MaskSwitchedIVF beat ExactSIMD p50 in **2/8** 1M cells and never reached 2× ExactSIMD at 5%–25%.

Build wall: HNSW 50K/100K/200K/GloVe/1M **62.83 / 104.38 / 217.52 / 22.79 / 692.00s**. IVF **1.44 / 2.13 / 6.91 / 0.35 / 15.98s**. 50K disk MaskSwitchedIVF **99,303,354 / 87,570,118** (**1.293×** raw FP32). 1M disk **684,324,770 / 598,380,639** (**1.337×** raw FP32).

**Honest verdict.** The recall half of the hypothesis holds: MaskSwitchedIVF keeps min Recall@10 **1.000** on every `hard_intrinsic` scale, GloVe, and all eight 1M cells. Fixed-`nprobe` does not. The speed half fails. Grid-mean p50 still belongs to ExactSIMD at 50K and GloVe, and to BudgetQuantHNSW at 100K/200K among recall-holding methods. At 1M, MaskSwitchedIVF is not 2×–5× faster than ExactSIMD at 5%–25%. Density-switch does beat always-FastScan on **130/224** cells and on **38/58** cells at 1%–5%, including both 1M 1% cells, but that local kernel win does not create an ExactSIMD crossover.

**Falsified / diagnosed.**
- The claim that MaskSwitched-IVF beats ExactSIMD by 2×–5× at 1M / 5%–25% while holding `>= 0.98` recall is false on this suite.
- The claim that a surviving-candidate budget of a few thousand is enough for 0.98 recall at 1M is false: holding recall required scoring essentially every matching id, so yield-budgeted probing visited almost every non-empty cluster.
- The claim that 1M IVF build stays `< 15s` is narrowly missed: measured **15.98s**.
- The claim that disk stays `~1.16×` FP32 is false: 50K raw disk is **1.293×** FP32 because both row-major SQ4 and packed FastScan blocks are stored.
- The claim that density-switching always beats always-FastScan at 1%–5% is incomplete: it wins **38/58** of those cells, not all of them.

## v11 — Dimension × k × Recall Pareto frontier sweep

**Hypothesis.** After v10, the remaining question is whether the Fast + Novel ranking is stable across embedding dimension, top-`k`, and target recall. A sweep of `D ∈ {128, 384, 768, 1536, 2048}` and `k ∈ {1, 10, 50, 100}` at target Recall@`k` `{0.90, 0.95, 0.98, 0.99}` should show whether MaskSwitched-IVF, 1-bit scan, SQ4 FastScan, or BudgetQuantHNSW owns the Pareto frontier once each method is allowed to retune yield budget, rerank `R`, `efSearch`, and work-budget `alpha`. The same run should also drop MaskSwitched-IVF disk from v10's **1.293×** raw FP32 back to `~1.15×` by storing one packed SQ4 layout.

**Measured outcomes.** Live suite wall **2322.32s**, plus optional 200K/768d **459.20s**. Archive: [`benchmarks/runs/v11_20270102/`](../benchmarks/runs/v11_20270102/), git SHA `b19475385ff2b0541dc9f809713df04e1928566f`. `N=100K` at every dimension including `D=2048`. `Q=16`. Equality predicates, uncorrelated and adversarial, `s ∈ {1%, 5%, 10%, 25%}`. A Pareto point is the fastest grid-mean p50 whose min-cell Recall@`k` meets the target.

Dimension × Recall winners at `k=10`:

- `D=128`: UpfrontSQ4FastScan at every tier (**4.040 / 4.040 / 4.040 / 4.213 ms**). 1-bit min-cell Recall@10 stops at **0.963**.
- `D=384`: 1-bit at `0.90/0.98/0.99` (**3.789 / 4.294 / 4.294 ms**); BudgetQuantHNSW at `0.95` (**4.050 ms**).
- `D=768`: 1-bit at every tier (**4.014 / 4.014 / 4.194 / 4.194 ms**), **1.50×–1.57×** ExactSIMD.
- `D=1536`: 1-bit at every tier (**4.269 / 4.269 / 4.862 / 4.862 ms**), **2.42×–2.75×** ExactSIMD.
- `D=2048`: 1-bit at every tier (**3.820 / 3.820 / 4.422 / 4.422 ms**), **2.15×–2.49×** ExactSIMD.

`k` × Recall winners at `D=384`:

- `k=1`: MaskSwitchedIVF at `0.90` (**3.885 ms**); BudgetQuantHNSW at `0.95/0.98/0.99` (**4.023 ms**).
- `k=10`: same as the `D=384` row above.
- `k=50`: 1-bit at `0.90/0.95` (**4.476 ms**); BudgetQuantHNSW at `0.98` (**4.624 ms**); ExactSIMD at `0.99` (**4.628 ms**).
- `k=100`: ExactSIMD at every tier (**4.444 ms**). 1-bit best min-cell Recall@100 is **0.942**; BudgetQuantHNSW best is **0.974**.

HNSW build wall at 100K: **49.21 / 112.44 / 183.71 / 382.90 / 484.86 s**. IVF: **0.76 / 2.34 / 4.19 / 10.20 / 15.40 s**. MaskSwitchedIVF disk vs raw FP32: **1.214 / 1.157 / 1.142 / 1.135 / 1.133×**. Optional 200K/`D=768`: 1-bit wins `0.90–0.98`; BudgetQuantHNSW wins `0.99` at **6.049 ms**.

**Honest verdict.** The dimension half of the hypothesis holds: once FP32 scans become bandwidth-heavy, 1-bit UpfrontQuantExactSIMD takes the `k=10` Pareto crown and reaches **2.42×–2.75×** ExactSIMD at `D=1536`. The `k` half falsifies a single global winner: at `k=100`, quantized shortlists miss the min-cell floor and ExactSIMD is the only method that holds Recall@100 `≥ 0.90`. MaskSwitchedIVF disk at `D=384` is **1.157×**, repairing the v10 **1.293×** miss, but IVF is not the overall Pareto winner.

**Falsified / diagnosed.**
- The claim that one compiled method owns every `(D, k, recall)` cell is false.
- The claim that 1-bit top-`4k` rerank is enough for Recall@100 `≥ 0.98` is false on this suite: best min-cell recall is **0.942**.
- The claim that MaskSwitched-IVF becomes the high-dimension latency champion is false: at `D=1536`/`D=2048` it beats ExactSIMD (**1.93× / 1.12×** at `R≥0.98`) and still loses to 1-bit.
- The claim that dropping the duplicate SQ4 copy cannot reach `~1.16×` disk at `D=384` is false: measured **1.157×**. At `D=128` the same index is **1.214×** because FP32 itself is smaller.

## v12 — Real-world VectorDB filtered-retrieval scenarios

**Hypothesis.** The v11 Pareto winners should transfer to production filtered-retrieval shapes at LLM embedding widths `D=768` and `D=1536`, `N=100K` (plus `N=200K` at `D=768`). A zero-tuning `AdaptiveFilteredRouter` that reads only `(D, k, |S|, target_recall)` should match or beat every static method on the aggregate real-world workload without dropping recall on any scenario.

**Measured outcomes.** Live suite wall **4352.47s**. Archive: [`benchmarks/runs/v12_20270102/`](../benchmarks/runs/v12_20270102/), git SHA `b256bbc049591a30f86a7ddbf9a2221939ce5234`. Five scenarios: multi-tenant ACL, ecommerce compound, time-window drift, multi-label AND/NOT, geo/compliance. Filter evaluation and ANN search are timed separately. `Q=12` at 100K, `Q=8` at 200K, `k=10`.

Frozen v11 shortlists did not transfer: 1-bit `R=1000` and IVF yield `1024` missed whale-tenant Recall@10. v12 therefore uses a recall-safe floor: 1-bit rerank **4000** at 100K and **8000** at 200K, FastScan/IVF rerank at least **400**, and IVF yield equal to the full match set.

Aggregate ANN p50 / min Recall@10 at `R≥0.98`:

- 100K/`D=768`: 1-bit **0.817 / 1.000**, router **0.896 / 1.000**, BudgetQuant **0.955 / 1.000**, ExactSIMD **1.396 / 1.000**.
- 100K/`D=1536`: BudgetQuant **1.052 / 1.000**, 1-bit **1.119 / 1.000**, router **1.322 / 1.000**, ExactSIMD **3.013 / 1.000**.
- 200K/`D=768`: 1-bit **1.759 / 1.000**, router **1.911 / 1.000**, ExactSIMD **7.810 / 1.000**. BudgetQuant min recall **0.600**.

Mean filter p50: **0.826 / 0.854 / 1.805 ms**. Cell winners over 96 cells: ExactSIMD **54**, BudgetQuantHNSW **25**, MaskSwitchedIVF **10**, 1-bit **4**, router **3**.

**Honest verdict.** The transfer half of the hypothesis is only partly true. After the recall-safe shortlist lift, 1-bit remains the aggregate latency winner at `D=768`, but BudgetQuantHNSW takes 100K/`D=1536` and ExactSIMD takes most small-`|S|` cells. MaskSwitchedIVF wins the intra-tenant whale cells. The router half fails: `AdaptiveFilteredRouter` keeps min Recall@10 **1.000** on every scenario and still loses aggregate p50 to 1-bit at `D=768` and to BudgetQuantHNSW at 100K/`D=1536`.

**Falsified / diagnosed.**
- The claim that frozen v11 Pareto configs hold `R≥0.98` on correlated tenant filters is false: whale-tenant 1-bit min recall fell to **0.900** at 200K before the rerank lift, and IVF yield `1024` fell to **0.300–0.700** on the same shape.
- The claim that a `(D, k, |S|, target_recall)` router beats every static method on the aggregate real-world workload is false on this suite.
- The claim that BudgetQuantHNSW is a safe high-recall default at 200K is false: min Recall@10 **0.600** on the whale tenant and **0.900** on geo `bloc_regions`.

## v14 — Public filtered-ANN datasets and real external engines

**Hypothesis.** The compiled lab winners should be re-measured on genuine public embeddings and real attributes, head-to-head against real FAISS, hnswlib, native Qdrant, and compiled ACORN, with exact FP32 ground truth.

**Measured outcomes.** Live suite wall **519.50s**. Archive: [`benchmarks/runs/v14_public_external_20270102/`](../benchmarks/runs/v14_public_external_20270102/). Dataset A: Qdrant DBpedia OpenAI-3-large 1536-d, N=100K. Dataset B: BigANN YFCC first 100K of the 1M CLIP slice, D=192, real year/month/camera/country. Q=16, k=10. Qdrant native musl **1.21.0**. ACORN compiled from the Stanford FAISS fork after a CMake 3.28 include-dir patch.

Lab methods held min Recall@10 **1.000** on DBpedia. ExactSIMD won 5/6 DBpedia regimes among recall-holding methods; 1-bit won the 30% text-length whale (**3.418 vs 10.775 ms**). On YFCC, ExactSIMD held **1.000** and won tight cells; unrotated 1-bit collapsed on medium/whale D=192 filters. RaBitQ-style rotation lifted YFCC 1-bit min recall from **0.400** to **1.000** at R=4000, and did not reduce the DBpedia rerank floor (R=400 either way).

**Honest verdict.** Public data plus real external engines do not overturn the N=100K exact-scan result on tight/medium filters. FAISS IDSelector and ACORN often miss 0.98 at the measured search widths. hnswlib Python filters hold recall and pay a large callback tax. Qdrant native holds several tight cells and drops on some whales.

**Falsified / diagnosed.**
- The claim that a modest FAISS HNSW/IVF IDSelector setting is a recall-safe public baseline is false on these tight filters, including after `efSearch=512` / `nprobe=128`.
- The claim that unrotated 1-bit is a safe YFCC D=192 default is false.
- ACORN built and ran; it did not win the recall-constrained public suite.
