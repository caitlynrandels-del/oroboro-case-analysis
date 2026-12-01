# weather — Oroboro ecosystem on public weather records

Speculative, exploratory structural modeling of public tornado / severe-weather records and an everyday-weather layer, run through the same concurrent 3D ecosystem tank used for the case analyses. **No operational, forecast, or safety claims.** Oasis and Levy scores are routing and bookkeeping inside the framework, not a skill test of the atmosphere and not a forecast product.

Results page (private by default; the owner may need to share it):

https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/cf9abe10-3311-4572-a872-603c78f60566

## Pre-registration hashes

Predicates were fixed before the ensemble runs.

| Layer | File | sha256 |
|---|---|---|
| Severe (v1) | `code/prereg.json` | `9049eecce6f8e9a805171f52bea81af0ee301bca54b49c7ee49cd5c10056f397` |
| Everyday (v2) | `code/prereg_v2.json` | `b04ae9406d8e2c05f1b7ab6aba2cde789166c2f74c6d6e00e19d5d34e597d813` |

Copies of those hashes also live in `data/prereg.sha256` and `data/prereg_v2.sha256`.

## What's in this folder

```
weather/
  README.md                 this file
  MANIFEST.json             every original file (path, size, sha256, how it is stored)
  MANIFEST.sha256.txt       the same list as a flat checksum file
  code/                     launcher, fetch/build/run/analyze scripts, prereg, manifests
  data/                     register.jsonl, logs, sha256 files, and (after unpack) raw inputs
  figs/                     SVG wrappers of the PNG figures (severe + figs/v2 everyday)
  midi/                     consensus MIDI read-outs as base64 (decode notes below)
  out/                      metrics, tables, CSVs, and (after unpack) pickles and run shards
  _packed/                  split, base64-encoded tar.gz / tar.xz archives of the heavy binaries
```

`launcher.py` is an [ADAPTATION] of the data-ingest idea in `oroboro-launcher` / `magnetic-launch` / `State-Engine-Interface`. Every fetch is logged to `data/register.jsonl` (severe entries plus everyday-v2 entries with `layer="everyday-v2"`). The tank itself is the existing `ecosystem/` code, imported unchanged.

Two layers sit side by side; the severe-layer files were not rewritten for v2.

- **Severe (v1):** `pick_days.py` → `fetch_hrrr.py` → `fetch_events.py` → `fetch_extra.py` → `build_data.py` → `run_ensemble.py` → `analyze_weather.py` → `metrics_weather.py` → `climatology.py` → `figs_weather.py` → `page_tables.py` → `register_table.py`.
- **Everyday (v2):** `fetch_wx.py` → `build_wx_data.py` → `build_wx_cases.py` → `run_wx_ensemble.py` → `analyze_wx_data.py` / `analyze_wx_tank.py` → `figs_wx.py` / `register_table_v2.py`. Data under `data/v2/raw`, results under `out/v2`, figures under `figs/v2`.

Public sources only (HRRR on AWS `noaa-hrrr-bdp-pds` and NOMADS, SPC, IEM, NCEI / GHCN-Daily, `api.weather.gov`).

## Encoding (why some paths look different)

The GitHub connector used to publish this repo is text-only and has a small per-file payload, so the tree is stored the same way as `ecosystem/`, `ramsey/`, and `peterson/`:

- **PNG/GIF figures** are SVG wrappers (pixels embedded; large ones may be JPEG, not vector-traced). The original image bytes are also in the `other-binary` packed archive.
- **MIDI** files are `*.mid.b64`. Decode with `base64 -d NAME.mid.b64 > NAME.mid`.
- **`code/_lz76.so`** is `code/_lz76.so.b64` (the C source `_lz76.c` is stored as text).
- **HRRR grib2, NCEI dumps, pickles, zips, and other large/binary inputs and run outputs** are in `weather/_packed/` as split base64 parts of `tar.gz` or `tar.xz` archives. They are not omitted.

Rebuild the original `/workspace/weather-eco` layout with:

```bash
python3 tools/unpack_weather.py                  # extracts inside weather/
python3 tools/unpack_weather.py --dest /workspace/weather-eco
```

`setup_workspace.sh` in the repo root does that second form after linking the folder.

## What is not in the repo, and why

- **`venv/`** — a local CPython 3.13 virtualenv, not portable, not part of the analysis.
- **`code/__pycache__/`** — bytecode, regenerable.
- **`raw/`** at the weather-eco top level — an empty directory.

`MANIFEST.json` lists every other original file (2,972 files, about 1.41 GB). After unpack, checksums should match.

## How to run

Needs the ecosystem tank plus the extra weather packages (`pandas`, `shapely`, `pygrib`, and the shared `requirements.txt` stack). The scripts were written against fixed `/workspace/weather-eco` and `/workspace/ecosystem` paths; use `setup_workspace.sh` to recreate them.

```bash
bash setup_workspace.sh
cd /workspace/weather-eco
# severe and everyday pipelines are launched from code/; see the run order above
```

Speculative modeling only. Not a forecast system.
