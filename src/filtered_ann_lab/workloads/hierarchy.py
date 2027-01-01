"""Depth-5 Zipfian ltree/CoBAC hierarchy with grants, unions, and revocation."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.workloads.vectors import ClusteredDataset

LEVEL_NAMES = ("org", "dept", "team", "proj", "doc")


def _zipf_choice(rng: np.random.Generator, n: int, size: int, s: float = 1.2) -> np.ndarray:
    ranks = np.arange(1, n + 1, dtype=np.float64)
    weights = 1.0 / np.power(ranks, s)
    weights /= weights.sum()
    return rng.choice(n, size=size, p=weights).astype(np.int32)


@dataclass
class Hierarchy:
    paths: list[str]
    path_of: np.ndarray
    node_members: dict[str, np.ndarray]
    node_bitmaps: dict[str, BitMap]
    children: dict[str, list[str]]
    roots: list[str]


@dataclass
class GrantQuery:
    query: np.ndarray
    roots: tuple[str, ...]
    kind: str  # "narrow" | "union"


@dataclass
class HierarchicalGrantWorkload:
    dataset: ClusteredDataset
    hierarchy: Hierarchy
    narrow_queries: list[GrantQuery] = field(default_factory=list)
    union_queries: list[GrantQuery] = field(default_factory=list)
    revoke_sequence: list[tuple[str, ...]] = field(default_factory=list)


def _ancestors(path: str) -> list[str]:
    parts = path.split(".")
    out = []
    for i in range(1, len(parts) + 1):
        out.append(".".join(parts[:i]))
    return out


def build_hierarchy(n: int, seed: int = 0) -> Hierarchy:
    """Assign each vector a depth-5 Zipfian path org.dept.team.proj.doc."""
    rng = np.random.default_rng(seed)
    n_org = 8
    n_dept = 6
    n_team = 5
    n_proj = 4
    orgs = _zipf_choice(rng, n_org, n, s=1.15)
    depts = _zipf_choice(rng, n_dept, n, s=1.1)
    teams = _zipf_choice(rng, n_team, n, s=1.05)
    projs = _zipf_choice(rng, n_proj, n, s=1.0)

    paths: list[str] = []
    members: dict[str, list[int]] = {}
    children: dict[str, list[str]] = {}
    roots = [f"o{i}" for i in range(n_org)]

    for i in range(n):
        path = f"o{int(orgs[i])}.d{int(depts[i])}.t{int(teams[i])}.p{int(projs[i])}.v{i}"
        paths.append(path)
        anc = _ancestors(path)
        for depth, node in enumerate(anc):
            members.setdefault(node, []).append(i)
            if depth > 0:
                parent = anc[depth - 1]
                kids = children.setdefault(parent, [])
                if node not in kids:
                    kids.append(node)
        children.setdefault(path, [])

    node_members = {k: np.asarray(v, dtype=np.int32) for k, v in members.items()}
    node_bitmaps = {
        k: BitMap(v.astype(np.uint32).tolist()) for k, v in node_members.items()
    }
    return Hierarchy(
        paths=paths,
        path_of=np.arange(n, dtype=np.int32),
        node_members=node_members,
        node_bitmaps=node_bitmaps,
        children=children,
        roots=roots,
    )


def _nodes_at_depth(hierarchy: Hierarchy, depth: int) -> list[str]:
    # depth 0 = org, 1 = dept, ...
    out = []
    for node in hierarchy.node_members:
        if node.count(".") == depth:
            out.append(node)
    return out


def generate_hierarchy_workload(
    dataset: ClusteredDataset,
    n_narrow: int = 20,
    n_union: int = 20,
    n_revoke_steps: int = 16,
    seed: int = 1,
) -> HierarchicalGrantWorkload:
    rng = np.random.default_rng(seed)
    hierarchy = build_hierarchy(dataset.n, seed=seed)
    n = dataset.n

    # Narrow grants: prefer proj/team nodes with selectivity < 0.5%.
    candidates = []
    for depth in (3, 2, 1):
        for node in _nodes_at_depth(hierarchy, depth):
            sel = hierarchy.node_members[node].size / n
            if 0 < sel < 0.005:
                candidates.append(node)
    if not candidates:
        # Fall back to the smallest non-leaf nodes.
        internals = [
            (node, hierarchy.node_members[node].size)
            for node in hierarchy.node_members
            if node.count(".") < 4
        ]
        internals.sort(key=lambda kv: kv[1])
        candidates = [n_ for n_, sz in internals if sz > 0][: max(8, n_narrow)]

    narrow_queries: list[GrantQuery] = []
    for i in range(n_narrow):
        root = candidates[int(rng.integers(0, len(candidates)))]
        q = dataset.queries[i % dataset.queries.shape[0]]
        narrow_queries.append(GrantQuery(query=q, roots=(root,), kind="narrow"))

    union_pool = [
        node
        for node in _nodes_at_depth(hierarchy, 2) + _nodes_at_depth(hierarchy, 3)
        if hierarchy.node_members[node].size > 0
    ]
    if not union_pool:
        union_pool = candidates
    union_queries: list[GrantQuery] = []
    for i in range(n_union):
        k_roots = int(rng.integers(2, 6))
        k_roots = min(k_roots, len(union_pool))
        roots = tuple(rng.choice(union_pool, size=k_roots, replace=False).tolist())
        q = dataset.queries[i % dataset.queries.shape[0]]
        union_queries.append(GrantQuery(query=q, roots=roots, kind="union"))

    # Revocation churn: start from a union grant and drop one root at a time.
    start_roots = union_queries[0].roots if union_queries else (candidates[0],)
    revoke_sequence: list[tuple[str, ...]] = [tuple(start_roots)]
    live = list(start_roots)
    for _ in range(n_revoke_steps):
        if len(live) > 1:
            drop = live.pop(int(rng.integers(0, len(live))))
            _ = drop
        elif candidates:
            live = [candidates[int(rng.integers(0, len(candidates)))]]
        revoke_sequence.append(tuple(live))

    return HierarchicalGrantWorkload(
        dataset=dataset,
        hierarchy=hierarchy,
        narrow_queries=narrow_queries,
        union_queries=union_queries,
        revoke_sequence=revoke_sequence,
    )


def union_ids(hierarchy: Hierarchy, roots: tuple[str, ...] | list[str]) -> np.ndarray:
    acc = BitMap()
    for root in roots:
        bm = hierarchy.node_bitmaps.get(root)
        if bm is not None:
            acc = acc.union(bm)
    if len(acc) == 0:
        return np.empty(0, dtype=np.int32)
    return np.fromiter(acc, dtype=np.int32, count=len(acc))
