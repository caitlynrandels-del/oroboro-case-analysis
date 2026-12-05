# oroboro-case-analysis

Speculative structural modeling of two public criminal-case records, plus a public weather study, with the Oroboro framework, as a **concurrent 3D ecosystem simulation** ("fish tank"). Everything here is built from public material only.

## Disclaimer (read first)

- **Speculative, armchair modeling on public records.** It reaches **no conclusion about guilt or innocence**, names **no perpetrator or alternative suspect**, and **solves nothing**.
- The weather work is **speculative and exploratory**. It makes **no operational, forecast, or safety claims**, and it is not a forecast product.
- Oasis salience and Levy weights are routing and bookkeeping inside the framework. They are not tests of truth and not likelihoods.
- Binary-condensation and MIDI encodings are **representational transforms of the text, not evidence**.
- Items labeled `SYN.*` (pop-ups) are **synthetic placeholders**, never case facts.
- Public data only. Source PDFs and OCR scans of police reports or warrants are **not** stored here; see the `SOURCES.md` files for links. Nothing in this repo restores a name that a public copy had redacted.
- **Legal status, stated neutrally.**
  - *Peterson:* a jury convicted Scott Peterson in 2004 of the murders of Laci Peterson and the couple's unborn son Conner. The California Supreme Court affirmed the convictions and reversed the death sentence in 2020, and he was resentenced to life without parole in 2021. A habeas petition was denied on 27 Apr 2026 as procedurally barred or lacking a prima facie showing; a denial is a ruling on procedure and showing, not a finding that any claim is true or false. Details and caveats are in `peterson/ECOSYSTEM_RESULT.md`.
  - *Ramsey:* the JonBenét Ramsey case is listed by Boulder PD as an open homicide with retesting underway. No one has been charged. A 1999 grand jury's true bills were never signed into charges, and the DA's 2008 letter on touch DNA is the office's position, not a court finding. Details are in `ramsey/SEQUENTIAL_APPENDIX.md`.
- A model of real deaths of real people. It makes no claim about what happened.

## Results (Grok canvas Pages)

| Case | Page | Repo copy |
|---|---|---|
| JonBenét Ramsey: ecosystem result with the sequential pass as a collapsed appendix | https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/4b96b5ac-9f76-4648-9368-e3543a565705 | [ramsey/ECOSYSTEM_RESULT.md](ramsey/ECOSYSTEM_RESULT.md), [appendix](ramsey/SEQUENTIAL_APPENDIX.md) |
| Scott Peterson: ecosystem result | https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/f1df22c6-8631-4d93-8259-316d28473ddd | [peterson/ECOSYSTEM_RESULT.md](peterson/ECOSYSTEM_RESULT.md) |
| Public weather (severe tornado layer plus everyday-v2) | https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/cf9abe10-3311-4572-a872-603c78f60566 | [weather/README.md](weather/README.md) |

The Pages are private by default; the links may need the owner to share them. The Markdown copies in this repo carry the same tables, numbers and text. The weather page is the results view; this repo holds the code, register, data and outputs.

## Method overview

**Current method: the ecosystem tank (`ecosystem/`).** Nothing runs in stages. All observables enter one synchronous 3D space-time tank together (Ramsey: 87 observables plus the 31 sentences of the ransom note; Peterson: 96 observables) and every component acts on the shared state on every tick until the partition is steady (window-averaged partitions agree at Rand >= 0.97 on three consecutive windows). The weather study uses the same tank, with a data-ingest launcher (`weather/code/launcher.py`, an [ADAPTATION]) feeding public HRRR, SPC, IEM, NCEI, GHCN-Daily and `api.weather.gov` records.

| Tank element | What it is |
|---|---|
| Water | salience diffusion |
| Plants | the NaCl polarity mesh on typed edges plus live bonds that ripen in the tank |
| Fish | Oasis foragers with the Transcriber chronicling every bite |
| Cleaner fish | relay isolate/recombine (`oroboro-core.js`) |
| Sponge, homeostasis | Levy, load and temperature bookkeeping |
| Coordinates | Ramsey: schematic room coordinates from Paula Woodward's public plans; Peterson: UTM offsets from Berkeley Marina, Modesto at city level only |
| Language to math | text -> 8-bit UTF-8 bits -> DEFLATE/run-length/Lempel-Ziv condensation and NCD, used only as text-similarity springs and a read-out |
| Pop-ups | synthetic observables, charge flips, linguistic snippets, RNG re-seeds, all logged |

230 runs (16 default seeds, 19 named configurations x 4 seeds, shared-tank runs) support a stability report: which clusters persist across seeds, which depend on the seed, and where traces overlap in space and time. `oroboro_ecosystem.py` does **not** exist in any Oroboro repo; the tank is new code (`ecosystem/tank.py`) around the repo classes, which are imported unchanged.

**History (kept for comparison, superseded by the ecosystem result):**
- Ramsey: a sequential pass through the Oroboro pipeline, a sandbox framing (free variables, whole vs decomposed vs recombined) and a "pip" holding area loop. See [ramsey/SEQUENTIAL_APPENDIX.md](ramsey/SEQUENTIAL_APPENDIX.md). Its hypothesis-class coding is an [ADAPTATION] with no native construct in the framework.
- Peterson: sandbox v1 (consolidation), v2 (3D mesh addendum), v3 (path trace on real topography, **stopped before completion**) and v4 (concurrent sandbox). See [peterson/reports/](peterson/reports/).

## Layout

```
README.md  .gitignore  requirements.txt  setup_workspace.sh
ramsey/       README, ECOSYSTEM_RESULT.md, SEQUENTIAL_APPENDIX.md, SOURCES.md, oro/ (sequential-pass code + result.json), data/ (reference texts)
peterson/     README, ECOSYSTEM_RESULT.md, SOURCES.md, reports/ (v1..v4), sandbox_v4/ (scripts, JSON, run shards, figs), pass_v1_v3/ (scripts, JSON, maps)
ecosystem/    tank.py runner.py cases.py wires.py geo_ramsey.py ling.py overlaps.py binary_analysis.py midi_eval.py analyze.py figs.py,
              config_default.json, out/summary.json, out/popup_logs.json, logs, figs/ (SVG), midi/ (CSV + base64)
weather/      launcher and analysis code (severe + everyday-v2), prereg (sha256 in README), register, figs (SVG),
              midi (base64), small result tables, and _packed/ archives of the heavy public data and run pickles
tools/        png_to_svg.py, unpack_weather.py, page_to_markdown.mjs (+ shim/)
```

## How to run

The code was written on a box with fixed `/workspace/...` input paths. `setup_workspace.sh` recreates that layout with symlinks into this checkout, unpacks the weather archives, and clones the three public repos whose components the tank imports unchanged (`caitlynrandels-del/Oroboro`, `epilepsy-sim`, `oroboro-relay`):

```bash
bash setup_workspace.sh                   # needs git; creates /workspace/... (override with WS=...)
pip install -r requirements.txt           # node is also needed for the relay driver
cd /workspace/ecosystem
python3 runner.py --case ramsey --seed 20261128
python3 runner.py --case peterson --config config_default.json --set '{"proximity_threshold":0.4}'
python3 runner.py --ensemble --workers 7  # all 230 runs (about 27 MB of pickles, git-ignored)
python3 analyze.py && python3 figs.py     # regenerates out/summary.json, out/midi/*.mid and figs/*.png
# weather (after unpack): see weather/README.md; speculative, no operational or forecast claims
```

All tank parameters are in `ecosystem/config_default.json` (seed, proximity and Oasis thresholds, buffer fraction, Oasis and Levy weights, movement and space/time scales, overlap rule, `spring_cap`, pop-up rates).

## Not included, and why

- **Source PDFs and OCR scans** of police reports, warrants and court filings: linked in `ramsey/SOURCES.md` and `peterson/SOURCES.md`, not copied (size, copyright, and redaction safety).
- `ecosystem/out/runs/` (about 27 MB of per-run pickles), `arrays.pkl`, the downloaded floor-plan images (`plans/`), Census TIGER zips and DEM rasters: regenerate with the scripts.
- The single 7 MB `sandbox_runs.json` is stored as 10 shards in `peterson/sandbox_v4/sandbox_runs/` (the connector upload limit).
- Binary files: PNG figures are SVG wrappers (pixels embedded, large ones as JPEG; not vector-traced); `.mid` files are base64 plus CSV tables (`ecosystem/midi/`, `weather/midi/`).
- Weather heavy inputs (HRRR grib2, NCEI dumps, everyday raw feeds) and run pickles **are** included, as split base64 `tar.gz` / `tar.xz` parts under `weather/_packed/`. Restore them with `python3 tools/unpack_weather.py`. The local `venv/` and `__pycache__/` from the original box are not stored.
- `peterson/*/verify_*.py` need local copies of the source texts (`prep_text`) that are not distributed here.
- `ramsey/data/wiki.txt` is Wikipedia text (CC BY-SA 4.0, "Killing of JonBenet Ramsey"); `wolf.txt` is a truncated copy of the public order in Wolf v. Ramsey (N.D. Ga. 2003). Both are used only as reference prose for the binary-condensation baseline.

## Copyright / License
Copyright (c) 2026 Caitlyn Connor Randels. All rights reserved.

Viewing and interacting with the site at https://ccrandels.com/ is permitted. Copying, modifying, redistributing, or reusing the code, design, data, or concepts (including Oroboro, Orb logic, Unified System, and RMF) without written permission is prohibited.
