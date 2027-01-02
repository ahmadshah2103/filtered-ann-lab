# A plain-language guide to filtered search terms

This page is for readers who do not work on search engines. It explains the words used in the v14 paper and benchmark report.

## The basic job

Imagine a library of 100,000 cards. Each card has:

- a **vector** (also called an **embedding**): a long list of numbers that stands for the meaning of a Wikipedia article, a photo, or a product
- a few **attributes**: year, country, camera, topic tags, article length

A user asks: “Find the 10 cards most similar to this question, **but only** among cards from Germany, or only among long articles, or only among Canon photos from 2007.”

That mixed request is **filtered nearest-neighbor search**.

## Words you will see

**Vector / embedding.**  
A numeric fingerprint of an item. Similar items have fingerprints that sit close together. Dataset A uses 1,536-number OpenAI fingerprints. Dataset B uses 192-number photo fingerprints.

**Dimension (`D`).**  
How many numbers are in one fingerprint. Larger `D` usually makes exact comparison more expensive.

**`N`.**  
How many items are in the library. v14 uses `N = 100,000`.

**Query.**  
The fingerprint of the user’s question or example.

**`k` / Recall@10.**  
`k=10` means “return 10 answers.” **Recall@10** asks: of the 10 true best allowed answers, how many did the system actually return? `1.000` means it found all of them. `0.900` means it missed about one of the ten.

**Exact search.**  
Compare the query with every allowed card and keep the true best 10. Slow if many cards are allowed; perfect recall.

**Approximate search (ANN).**  
Skip some cards to go faster. The risk is missing a true neighbor. ANN means Approximate Nearest Neighbor.

**Filter / predicate.**  
The rule that decides which cards are allowed. Examples: “country is Germany,” “year between 2004 and 2008,” “has both tags american AND school.”

**Selectivity.**  
The fraction of the library that survives the filter.  
- **Tight** ≈ 0.1%–1% (few survivors)  
- **Medium** ≈ 2%–10%  
- **Whale / broad** ≈ 20%–40% (a large slice of the library)

**Match set `A`.**  
The list of allowed card IDs after the filter is applied.

**Latency, p50 / p95 / p99.**  
How long one search takes, in milliseconds. p50 is the typical query. p99 is a slow query near the tail.

**Index.**  
A precomputed helper structure that tries to avoid looking at every card. Building it costs time up front.

**HNSW.**  
A popular graph index. Each card is linked to a handful of neighbors. Search walks the graph. Filters can break the walk if many neighbors are forbidden.

**IVF.**  
An index that first groups cards into clusters, then searches only some clusters. Fast when the right clusters are probed; incomplete if too few clusters are probed (`nprobe`).

**ID selector / bitmap / filter callback.**  
The mechanism an engine uses to skip forbidden IDs during search.

**Rerank.**  
A cheap first pass proposes a shortlist; a slower exact comparison reorders that shortlist. The shortlist length is `R`.

**1-bit scan.**  
Each fingerprint is reduced to a string of plus/minus signs. Comparing signs is cheap. The shortlist is then reranked with the original numbers.

**RaBitQ.**  
A published 1-bit compression method for ordinary (usually unfiltered) nearest-neighbor search. It often **rotates** the vectors first so the sign bits carry more information. This lab’s 1-bit scan is related in spirit, not a full RaBitQ implementation. v14 tests whether that rotation idea helps.

**ACORN.**  
A published graph index designed for filtered search. It adds extra links so the walk can jump across forbidden cards. v14 builds the real ACORN code and measures it.

**FAISS.**  
A widely used open-source similarity-search library from Meta. v14 uses its exact flat index, IVF index, and HNSW index with ID filters.

**hnswlib.**  
A compact HNSW library. Its Python API can take a filter function.

**Qdrant.**  
A real vector database server. v14 runs the native Qdrant program, stores the real attributes as payload, and asks Qdrant to filter and search.

**Qdrant `:memory:` client.**  
A Python convenience mode that is **not** the native server. v14 does not use it for numbers.

**ExactSIMD.**  
This lab’s compiled exact scan over the match set. It is the ground-truth method and, on these public 100K tests, usually the fastest method that still finds every true neighbor.

**AdaptiveFilteredRouter.**  
A small dispatcher: if very few cards survive the filter, do an exact scan; otherwise use the lab’s usual quantized method.

**Ground truth.**  
The true top-10 allowed answers, computed by exact search. Every other method is scored against this list.

**Public dataset.**  
Data anyone can download, with real embeddings and real attributes, not numbers invented by the benchmark author.

## How to read a result line

`ExactSIMD 0.261 / 1.000` means: typical search took 0.261 milliseconds, and every query recovered the true top 10.

`FAISS-HNSW 1.751 / 0.000` means: typical search took 1.751 milliseconds, and at least one query found **none** of the true top 10. A fast miss is not a win.

## One-sentence map

Filtered search = find nearest vectors **after** throwing away items that fail a rule. Exact scan checks every survivor. Graph and cluster indexes try to check fewer survivors, and they must be judged on **both** speed and recall.
