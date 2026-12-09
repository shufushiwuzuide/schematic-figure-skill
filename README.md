# schematic-figure

A reusable Agent Skill for **scientific relationship schematics** (mechanism, structure,
hierarchy and workflow diagrams). It turns source material into an editable,
source-traceable figure: extract entities, interactions, containment and order with
verbatim evidence, map them to gene/protein/receptor/complex/compartment/device classes
and activation/inhibition/binding/modification/transport semantics plus structure
relations (contains → nested box, parallels → adjacency, precedes → temporal arrow),
lay out hierarchy and compartments, encode numeric data into colour/width with a
matching legend, render an editable SVG + vector PDF + 300-dpi PNG in one matplotlib
step (no external converter), and read the figure back to verify every element, marker,
nesting and legend.

## Layout

```
SKILL.md                      # runtime workflow
README.md                     # this file
SUBMISSION.md                 # usage / method / boundaries
GITHUB_URL.txt                # public repo link
assets/
  outline-template.json       # blank fill-in skeleton for model.json
scripts/
  parse_sources.py            # materials -> locator-indexed inventory (sha256 + text)
  extract_model.py            # deterministic candidate entity/relation scaffold
  model_check.py              # pre-render semantic validation (evidence, endpoints, direction)
  make_figure.py              # model.json -> editable SVG + PDF + 300-dpi PNG
  verify_figure.py            # figure read-back consistency check
  write_result.py             # result.json (echoes every output_contract field)
  check_result.py             # final contract/baseline/artifact-path validation
  init_result.py              # early honest result floor (null + reason)
  edit_figure.py              # source-preserving local SVG edits
  smoke_test.py               # full-chain self-check on the synthetic example
symbols/symbols.json          # relation end markers + entity shapes + directions (single source of truth)
references/
  biological-rules.md         # naming / relation / topology / data rules
  model-schema.md             # model.json fields and finding codes
  symbol-conventions.md       # drawing grammar and traceability
  output-schema.md            # result.json contract
examples/
  synthetic-rtk/              # explicit synthetic interface fixture (not a case answer)
```

## Minimal invocation

```bash
python scripts/model_check.py examples/synthetic-rtk/model.json
python scripts/make_figure.py examples/synthetic-rtk/model.json -o figure.svg --report layout.json
python scripts/verify_figure.py examples/synthetic-rtk/model.json figure.svg --pdf figure.pdf --png figure_300dpi.png --out verify.json
python scripts/smoke_test.py --work /tmp/smoke
```

Python 3.9+, `matplotlib` only. No network, no cairosvg/browser, no installation
step. At evaluation time files live under `/skills/weekly-skill`.

## Limits

Statistical testing, differential analysis, experimental design and decorative
illustration without a source are out of scope. Unknown direction is drawn dashed
with `?`; indirect evidence is dashed; a missing value is drawn with the missing
colour and never as zero.
