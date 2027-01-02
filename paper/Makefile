# Rebuild tables, figures, and the PDF from immutable archives.
PYTHON ?= python3
ROOT := $(abspath ..)

.PHONY: all assets pdf preview clean

all: assets pdf

assets:
	$(PYTHON) $(ROOT)/scripts/generate_paper_assets.py --paper-dir $(CURDIR)

pdf: main.tex references.bib tables/numbers.tex
	pdflatex -interaction=nonstopmode main.tex
	bibtex main
	pdflatex -interaction=nonstopmode main.tex
	pdflatex -interaction=nonstopmode main.tex

preview: pdf
	mkdir -p preview
	pdftoppm -png -r 140 main.pdf preview/page

clean:
	rm -f main.aux main.bbl main.blg main.log main.out main.toc main.fls main.fdb_latexmk
	rm -rf preview
