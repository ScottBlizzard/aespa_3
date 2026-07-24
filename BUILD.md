# Build and Validation

Run from `manuscript/`:

```powershell
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
bibtex paper
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex
```

Then run from the repository root:

```powershell
python validate_rewrite.py
```

The baseline intentionally fails the strict source-pattern portion because
`STRICT_COMPLIANCE_GAPS.md` records formatting debt that the rewrite must
remove. The rewritten submission must report:

```text
PASS_GPTPRO_REWRITE_CONTRACT
```

Also run `pdffonts manuscript/paper.pdf` and verify that no font has type 3.
Render every page to images and inspect figures, tables, equations, margins,
and the page-8 reference boundary visually.
