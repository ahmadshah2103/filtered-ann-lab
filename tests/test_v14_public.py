"""v14 public-dataset helpers stay self-contained and never download corpora."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.workloads.v14_public import (
    PublicDataset,
    _band_for,
    _ids_from_mask,
    _pick_value_in_band,
    build_yfcc_regimes,
    materialize_queries,
    qdrant_filter_from_spec,
    read_u8bin,
)


def test_u8bin_roundtrip(tmp_path):
    path = tmp_path / "toy.u8bin"
    n, dim = 5, 4
    payload = np.arange(n * dim, dtype=np.uint8)
    with path.open("wb") as fh:
        fh.write(np.asarray([n, dim], dtype="<i4").tobytes())
        fh.write(payload.tobytes())
    got = read_u8bin(path)
    assert got.shape == (n, dim)
    assert got.dtype == np.float32
    np.testing.assert_array_equal(got.reshape(-1), payload.astype(np.float32))


def test_selectivity_band_and_pick():
    values = np.array(["a"] * 5 + ["b"] * 40 + ["c"] * 300 + ["d"] * 655, dtype=object)
    picked = _pick_value_in_band(values, "medium")
    assert picked is not None
    value, mask, sel = picked
    assert value == "b"
    assert mask.sum() == 40
    assert _band_for(sel) == "medium"
    ids = _ids_from_mask(mask)
    assert ids.tolist() == list(range(5, 45))


def test_yfcc_regime_builder_and_query_materialize():
    n = 1000
    rng = np.random.default_rng(0)
    country = np.array(["US"] * 300 + ["JP"] * 40 + ["FR"] * 8 + ["ZZ"] * 652, dtype=object)
    camera = np.array(["Canon"] * 250 + ["NIKON"] * 80 + ["SONY"] * 20 + [""] * 650, dtype=object)
    month = np.array(["May"] * 200 + ["July"] * 50 + [""] * 750, dtype=object)
    year = rng.integers(2004, 2014, size=n, dtype=np.int32)
    dataset = PublicDataset(
        name="yfcc-toy",
        vectors=rng.normal(size=(n, 8)).astype(np.float32),
        queries=rng.normal(size=(12, 8)).astype(np.float32),
        metadata={"year": year, "month": month, "camera": camera, "country": country},
        payload_rows=[{} for _ in range(n)],
        manifest={"name": "yfcc-toy"},
        regimes=[],
    )
    regimes = build_yfcc_regimes(dataset)
    assert regimes
    bands = {row["band"] for row in regimes}
    assert "tight" in bands or "medium" in bands
    queries = materialize_queries(dataset, regimes, n_queries=4, seed=0)
    first = next(iter(queries.values()))
    assert len(first) == 4
    assert first[0].matching_ids.dtype == np.int32


def test_qdrant_filter_mapping():
    filt = qdrant_filter_from_spec({"kind": "and_country_camera", "country": "US", "camera": "Canon"})
    assert filt["must"][0]["key"] == "country"
    filt = qdrant_filter_from_spec({"kind": "tag", "tag": "film"})
    assert filt["must"][0]["match"]["value"] == "film"
