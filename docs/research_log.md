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
