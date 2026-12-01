import json, collections, glob, os
R = "/workspace/weather-eco"; rows = [json.loads(l) for l in open(R + "/data/register.jsonl")]; v = [r for r in rows if r.get("layer") == "everyday-v2"]
nws_ok = sum(1 for f in glob.glob(R + "/data/v2/raw/nws_obs/*.json") if len(json.load(open(f)).get("features", [])) > 0); nws_hist = sum(1 for f in glob.glob(R + "/data/v2/raw/nws_obs/*.json") if not os.path.basename(f).startswith("R1_"))
nws_hist_ok = sum(1 for f in glob.glob(R + "/data/v2/raw/nws_obs/*.json") if not os.path.basename(f).startswith("R1_") and len(json.load(open(f)).get("features", [])) > 0)
NOTE = {
 "IEM ASOS/METAR archive": ("mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=..&data=tmpf,dwpf,sknt,gust,mslp,alti,vsby,skyc1,p01i&report_type=3,4", "one hourly + special CSV per window (23 stations)", "YES - 21/21 windows"),
 "AWS Open Data noaa-ghcn-pds": ("noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz", "whole-record GET per station", "YES - 23/23 stations (+1 re-fetch for BNA after a wrong first station id). The bucket copy ends Feb 2025, so 2025-03 onward daily values come from the NCEI API"),
 "NCEI Access Data Service API": ("ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=..&dataTypes=TMAX,TMIN,PRCP,SNOW,SNWD,AWND&units=metric", "one GET per window (23 stations)", "YES - 21/21 windows, plus 21 re-fetches after the BNA id fix; current to the last complete day"),
 "NCEI GHCN-Daily metadata": ("ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt and ghcnd-inventory.txt", "GET text", "YES - station coordinates and period of record, used to match airports to GHCN ids"),
 "IEM AFOS text (CLI daily climate reports)": ("mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=CLI<STN>&sdate=..&edate=..", "one GET per station per event/control window", "YES - 184/184 requests; parsed max temperature on 96 percent of station-days"),
 "IEM AFOS text (AFD forecast discussions)": ("mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=AFD<WFO>&sdate=..&edate=..", "one GET per WFO per window (8 offices)", "YES - 168/168; kept as text, binary-condensed downstream"),
 "NWS API api.weather.gov station observations": ("api.weather.gov/stations/K<STN>/observations?start=..&end=..&limit=500", "1 station (KOKC) for each historical window, 23 for the recent window", f"PARTIAL - HTTP 200 for all 43, but {nws_hist_ok} of {nws_hist} historical windows returned any observation (API retention is short); recent window returned data for the 23 stations (capped at 500 per station)"),
 "HRRR AWS noaa-hrrr-bdp-pds (surface fields)": ("noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.YYYYMMDD/conus/hrrr.t18z.wrfsfcf00.grib2 (.idx + byte-range)", ".idx then byte-range GET per field (2 m T, 2 m Td, 10 m u/v, MSLP)", "YES - 21/21 centre days (18Z analysis); HRRR is only 2016 onward and was used for the centre day only"),
}
out = []
by = collections.OrderedDict()
for r in v: by.setdefault(r["source"], []).append(r)
for s, rr in by.items():
    n = len(rr); ok = sum(1 for r in rr if str(r["ok"]) in ("True", "true")); mb = sum(float(r.get("bytes") or 0) for r in rr) / 1e6; ep, how, res = NOTE.get(s, ("", "", ""))
    out.append(dict(source=s, endpoint=ep, method=how, requests=n, http_ok=ok, megabytes=round(mb, 1), result=res))
json.dump(dict(rows=out, total=len(v), ok=sum(r["ok"] in ("True", True) for r in v), failures=sum(r["ok"] not in ("True", True) for r in v), severe_entries=len(rows) - len(v), nws_hist_nonempty=nws_hist_ok, nws_hist_files=nws_hist), open(R + "/out/v2/register_table_v2.json", "w"), indent=1)
for o in out: print(o["source"], o["requests"], o["http_ok"], o["megabytes"])
print(len(v), len(rows) - len(v))
