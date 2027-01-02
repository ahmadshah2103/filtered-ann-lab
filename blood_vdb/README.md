# blood_vdb

Native VectorDB prototype in Anomaly Blood (`anomalyco/blood`, not `jkindrix/blood`).

The engine loads a compact `BVDB12` snapshot exported from the v12 real-world filtered-retrieval scenarios and runs three filtered-ANN methods:

| Method | Role |
|---|---|
| `BloodExact` | Bitset-masked FP32 L2 scan + top-k heap |
| `BloodQuant1Bit` | Packed sign-bit Hamming shortlist (`u64` XOR + popcount) + recall-safe FP32 rerank |
| `BloodAdaptive` | Selectivity router: `BloodExact` when `|S|` is at or below the v12 exact-scan cutoff, otherwise `BloodQuant1Bit` |

Filters are evaluated in Blood with equality, range, `AND`/`OR`/`NOT`, multi-label, and geo predicates. Filter time is reported separately from ANN search.

## Build and test

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
cd blood_vdb
blood test
blood build -o /tmp/blood_vdb
```

Python CI does not require Blood. `blood test` results are recorded in the v13 archive.

## Snapshot format

`scripts/export_v12_for_blood.py` writes the exact v12 vectors, packed 1-bit codes, metadata columns, queries, predicates, matching ids, and L2 ground truth.

```bash
python scripts/export_v12_for_blood.py --out-dir data/v13_blood --n 100000 --dim 768
/tmp/blood_vdb check data/v13_blood/multi_tenant_acl_n100000_d768.bvdb
/tmp/blood_vdb bench data/v13_blood/multi_tenant_acl_n100000_d768.bvdb /tmp/acl.json
```
