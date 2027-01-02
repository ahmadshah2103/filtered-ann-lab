# Filtered-ANN benchmark paper

Peer-review draft for arXiv (`cs.DB` / `cs.IR`) and VLDB EA&B / TMLR / Agents4Science.
Author: Ahmad Shah, Independent Researcher.

Every number in `main.tex` is either a generated macro from `tables/numbers.tex` or a cell in a generated table.
The generator reads only the immutable archives:

- `benchmarks/runs/v14_public_external_20270102/`
- `benchmarks/runs/v12_20270102/`
- `benchmarks/runs/v13_blood_vdb_20270102/`

## One-command rebuild

From the repository root, after installing TeX Live (`pdflatex`, `bibtex`) and the Python plot extra:

```bash
python -m pip install -e ".[dev]"
make -C paper
```

That regenerates `paper/tables/`, `paper/figures/*.pdf` and `*.png`, then compiles `paper/main.pdf`.

## Step by step

```bash
python scripts/generate_paper_assets.py
cd paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Render preview pages:

```bash
pdftoppm -png -r 140 paper/main.pdf paper/preview/page
```

## What CI runs

GitHub Actions stays offline: `ruff check src tests scripts && pytest`.
Those jobs do not install TeX Live and do not download the public corpora.
`tests/test_paper_assets.py` regenerates tables from the committed archives and checks the headline macros.

## Honesty notes baked into the draft

- Recall-holding means min Recall@10 $\ge 0.98$.
- Fast methods that miss that floor are reported as misses.
- hnswlib latency is the Python callback path.
- Qdrant latency includes localhost HTTP and payload filters.
- Scope is $N=100{,}000$ single-query latency.
