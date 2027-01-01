"""Shared fixtures: small clustered datasets and a built HNSW graph."""

from __future__ import annotations

import pytest

from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset


@pytest.fixture(scope="session")
def small_dataset():
    return generate_clustered_dataset(
        n_vectors=800, dim=32, n_queries=12, n_clusters=16, seed=7
    )


@pytest.fixture(scope="session")
def small_index(small_dataset):
    index = HNSWIndex(small_dataset.vectors, m=8, ef_construction=32, seed=7)
    index.build()
    return index
