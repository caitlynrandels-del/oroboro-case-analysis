#!/usr/bin/env python3
"""weather-eco launcher  [ADAPTATION].

What 'launcher' means in the Oroboro repos (checked 2026-11-30):
  * oroboro-launcher `oro` : a bash CLI that DETECTS a source type (xcode/swift/html/python) and RUNS it. No data ingest.
  * Oroboro/research/magnetic-launch + zipper-dna-blood/run_launch_zdb.py : physical launch case studies whose scripts show the
    Oroboro RUN PATTERN: Genesis seed -> Nexus register -> PrinciplesGate admit -> Dictator/Transcriber chronicle -> Levy assess -> damped recombine.
  * State-Engine-Interface api : the only ingest service (/api/v2/initialize uploads a dataset, then /step, /telemetry, /control).
No repo has a weather/data-ingest launcher, so this module adapts all three: oro's detect-then-run, the State-Engine 'initialize' idea
(manifest -> registered datasets -> world), and the Genesis/Nexus registration pattern (every fetch is registered, with outcome, in data/register.jsonl).
"""
import os, re, json, time, hashlib, urllib.request, urllib.error, gzip, io
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "data", "register.jsonl")
UA = {"User-Agent": "oroboro-weather-research/1.0 (public-data speculative study; contact: owner)"}

def detect_type(path_or_url, head=b""):
    """oro-style detection by extension / magic bytes."""
    p = path_or_url.lower().split("?")[0]
    if head[:4] == b"GRIB" or p.endswith((".grib2", ".grb2")): return "grib2"
    if p.endswith(".idx"): return "grib2-index"
    if head[:2] == b"PK" or p.endswith(".zip"): return "zip"
    if head[:2] == b"\x1f\x8b" or p.endswith(".gz"): return "gzip"
    if p.endswith((".geojson",)) or head.lstrip()[:1] == b"{": return "json"
    if p.endswith(".csv") or b"," in head[:300] and b"\n" in head[:600]: return "csv"
    if p.endswith((".html", ".htm")) or head.lstrip()[:5].lower() in (b"<!doc", b"<html"): return "html"
    if p.endswith((".gif", ".png", ".jpg")): return "image"
    return "text"

LAYER = None   # v2 extension: set to a layer tag (e.g. "everyday-v2") so new fetches are versioned separately in the same register
def log(rec):
    if LAYER: rec["layer"] = LAYER
    rec["t_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(REG, "a") as f: f.write(json.dumps(rec) + "\n")

def fetch(url, dest=None, purpose="", source="", rng=None, retries=2, timeout=60, keep=True, reg=True):
    """GET (optionally Range) and register the outcome. Returns bytes or None."""
    h = dict(UA)
    if rng: h["Range"] = f"bytes={rng[0]}-{rng[1]}"
    err = None; t0 = time.time(); code = None; data = None
    for a in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                code = r.status; data = r.read(); break
        except urllib.error.HTTPError as e:
            code = e.code; err = f"HTTP {e.code}"; 
            if e.code in (403, 404, 400): break
        except Exception as e:
            err = type(e).__name__ + ": " + str(e)[:80]
        time.sleep(1 + a)
    ok = data is not None and code in (200, 206)
    if ok and dest and keep:
        os.makedirs(os.path.dirname(dest), exist_ok=True); open(dest, "wb").write(data)
    if reg:
        log(dict(source=source, url=url, purpose=purpose, ok=ok, status=code, bytes=len(data) if data else 0, secs=round(time.time() - t0, 2),
                 range=list(rng) if rng else None, type=detect_type(url, data[:600] if data else b"") if ok else None, error=None if ok else err, saved=dest if ok and dest and keep else None))
    return data if ok else None

def parse_idx(txt):
    """.idx lines: n:byte:d=YYYYMMDDHH:VAR:level:fcst:  -> list of dict with byte range (end = next start - 1)."""
    rows = []
    for ln in txt.strip().splitlines():
        p = ln.split(":")
        if len(p) >= 6: rows.append(dict(n=int(p[0]), start=int(p[1]), var=p[3], level=p[4], fcst=p[5]))
    for i, r in enumerate(rows): r["end"] = rows[i + 1]["start"] - 1 if i + 1 < len(rows) else None
    return rows

def idx_subset(base, wanted, dest, source, purpose, timeout=120):
    """HRRR byte-range subset: fetch <base>.idx, select (var, level-substring) fields, merge adjacent ranges, Range-GET, concatenate into dest.
    wanted = list of (var, level_substring). Returns list of matched idx rows (or None when the index failed)."""
    txt = fetch(base + ".idx", purpose=purpose + " (index)", source=source, timeout=timeout)
    if txt is None: return None
    rows = parse_idx(txt.decode())
    sel = [r for r in rows if any(r["var"] == v and lv in r["level"] for v, lv in wanted)]
    if not sel: return []
    ranges = []
    for r in sel:
        if ranges and r["start"] == ranges[-1][1] + 1 and r["end"] is not None: ranges[-1][1] = r["end"]
        else: ranges.append([r["start"], r["end"] if r["end"] is not None else r["start"] + 5_000_000])
    out = b""
    for a, b in ranges:
        d = fetch(base, purpose=purpose + f" (bytes {a}-{b})", source=source, rng=(a, b), timeout=timeout)
        if d is None: return None
        out += d
    os.makedirs(os.path.dirname(dest), exist_ok=True); open(dest, "wb").write(out)
    return sel


# =====================================================================================================================
# v2 EXTENSION (everyday weather layer). Additive only: everything above is unchanged; existing data and results are untouched.
# New data -> data/v2/raw/..., new runs -> out/v2/..., register entries carry layer="everyday-v2".
# =====================================================================================================================
import datetime as _dt
from concurrent.futures import ThreadPoolExecutor
V2 = os.path.join(ROOT, "data", "v2"); V2RAW = os.path.join(V2, "raw")
IEM = "https://mesonet.agron.iastate.edu"
def set_layer(tag="everyday-v2"):
    global LAYER; LAYER = tag
def _d(s): return _dt.date.fromisoformat(s)
def src_ghcn_meta():
    """GHCN-Daily station list + inventory (NCEI) -> station matching by lat/lon."""
    for f in ("ghcnd-stations.txt", "ghcnd-inventory.txt"):
        fetch(f"https://www.ncei.noaa.gov/pub/data/ghcn/daily/{f}", f"{V2RAW}/ghcn/{f}", f"GHCN-Daily metadata {f}", "NCEI GHCN-Daily metadata", timeout=180)
def src_ghcn_station(gid):
    """AWS Open Data noaa-ghcn-pds by-station CSV (whole record) -> climatology 1991-2020 + daily values."""
    return fetch(f"https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{gid}.csv.gz", f"{V2RAW}/ghcn/{gid}.csv.gz", f"GHCN-Daily full record {gid}", "AWS Open Data noaa-ghcn-pds", timeout=180)
def src_ncei_access(gids, start, end, tag):
    """NCEI Access Data Service API (daily-summaries): same stations, window only. Used as an API cross-check of the AWS copy."""
    q = f"https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations={','.join(gids)}&startDate={start}&endDate={end}&dataTypes=TMAX,TMIN,PRCP,SNOW,SNWD,AWND&format=csv&units=metric"
    return fetch(q, f"{V2RAW}/ncei_access/{tag}.csv", f"NCEI Access Data Service daily-summaries {tag}", "NCEI Access Data Service API", timeout=120)
def src_asos(stations, start, end, tag):
    """IEM ASOS/METAR hourly archive: temp, dewpoint, wind, gust, MSLP, visibility, sky, 1-h precip. start/end ISO dates (end exclusive, UTC)."""
    a, b = _d(start), _d(end); st = "&".join(f"station={x}" for x in stations)
    q = f"{IEM}/cgi-bin/request/asos.py?{st}&data=tmpf&data=dwpf&data=relh&data=sknt&data=drct&data=gust&data=mslp&data=alti&data=vsby&data=skyc1&data=p01i&data=wxcodes&year1={a.year}&month1={a.month}&day1={a.day}&year2={b.year}&month2={b.month}&day2={b.day}&tz=UTC&format=onlycomma&latlon=yes&report_type=3&report_type=4"
    return fetch(q, f"{V2RAW}/asos/{tag}.csv", f"IEM ASOS hourly window {tag}", "IEM ASOS/METAR archive", timeout=180)
def src_cli(pil3, start, end, tag):
    """IEM AFOS text: NWS daily climate report (CLIxxx)."""
    q = f"{IEM}/cgi-bin/afos/retrieve.py?pil=CLI{pil3}&sdate={start}T00:00Z&edate={end}T00:00Z&limit=40&fmt=text"
    return fetch(q, f"{V2RAW}/cli/{tag}_{pil3}.txt", f"NWS daily climate report CLI{pil3} {tag}", "IEM AFOS text (CLI daily climate reports)", timeout=90)
def src_afd(wfo, start, end, tag):
    """IEM AFOS text: NWS Area Forecast Discussion (AFDxxx), kept as text and binary-condensed downstream."""
    q = f"{IEM}/cgi-bin/afos/retrieve.py?pil=AFD{wfo}&sdate={start}T00:00Z&edate={end}T00:00Z&limit=60&fmt=text"
    return fetch(q, f"{V2RAW}/afd/{tag}_{wfo}.txt", f"NWS Area Forecast Discussion AFD{wfo} {tag}", "IEM AFOS text (AFD forecast discussions)", timeout=90)
def src_nws_obs(station4, start, end, tag):
    """api.weather.gov station observations (the API keeps only a short recent history; historical windows are expected to be empty)."""
    q = f"https://api.weather.gov/stations/{station4}/observations?start={start}T00:00:00Z&end={end}T00:00:00Z&limit=500"
    return fetch(q, f"{V2RAW}/nws_obs/{tag}_{station4}.json", f"NWS API station observations {station4} {tag}", "NWS API api.weather.gov station observations", timeout=60, retries=1)
HRRR_SFC = [("TMP", "2 m above ground"), ("DPT", "2 m above ground"), ("UGRD", "10 m above ground"), ("VGRD", "10 m above ground"), ("MSLMA", "mean sea level")]
def src_hrrr_sfc(ymd, hh, tag):
    base = f"https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{ymd}/conus/hrrr.t{hh}z.wrfsfcf00.grib2"
    return idx_subset(base, HRRR_SFC, f"{V2RAW}/hrrr_sfc/{ymd}_t{hh}z_f00.grib2", "HRRR AWS noaa-hrrr-bdp-pds (surface fields)", f"HRRR 2 m T/Td, 10 m wind, MSLP {ymd} {hh}Z {tag}")
def launch_everyday(manifest, workers=5, only=None):
    """Manifest-driven launch (State-Engine 'initialize' idea): every request in the manifest is run and registered. Returns a summary."""
    set_layer("everyday-v2"); only = only or {"ghcn_meta", "ghcn", "ncei_access", "asos", "cli", "afd", "nws_obs", "hrrr_sfc"}; jobs = []
    if "ghcn_meta" in only: jobs.append(lambda: src_ghcn_meta())
    if "ghcn" in only:
        for g in manifest["ghcn_ids"].values():
            jobs.append(lambda g=g: src_ghcn_station(g))
    for w in manifest["windows"]:
        a, b = w["start"], w["end"]; tag = w["id"]
        if "asos" in only: jobs.append(lambda a=a, b=b, tag=tag: src_asos(manifest["stations"], a, b, tag))
        if "afd" in only:
            for o in manifest["wfos"]: jobs.append(lambda o=o, a=a, b=b, tag=tag: src_afd(o, a, b, tag))
        if "cli" in only and w["role"] in ("event", "control"):
            for st in manifest["stations"]: jobs.append(lambda st=st, a=a, b=b, tag=tag: src_cli(st, a, b, tag))
        if "ncei_access" in only: jobs.append(lambda a=a, b=b, tag=tag: src_ncei_access(list(manifest["ghcn_ids"].values()), a, b, tag))
        if "hrrr_sfc" in only: jobs.append(lambda w=w: src_hrrr_sfc(w["centre"].replace("-", ""), "18", w["id"]))
        if "nws_obs" in only:
            for st in (manifest["stations"] if w["role"] == "recent" else manifest["stations"][:1]):
                jobs.append(lambda st=st, a=a, b=b, tag=tag: src_nws_obs("K" + st, a, b, tag))
    with ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda f: f(), jobs))
    return dict(n_jobs=len(jobs), n_none=sum(1 for r in res if r is None))
