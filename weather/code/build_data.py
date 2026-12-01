"""Parse the raw public downloads for each study day into one pickle (out/day_<id>.pkl). Times are minutes since 12:00 UTC on the convective day (t=0)."""
import sys, os, re, io, json, glob, zipfile, gzip, pickle, datetime as dt
import numpy as np, pandas as pd, shapefile
from shapely.geometry import shape, Polygon
sys.path.insert(0, os.path.dirname(__file__)); import hrrr_extract as HX
R = HX.R; RAW = R + "/data/raw"; OUT = R + "/out"; os.makedirs(OUT, exist_ok=True)
DAYS = json.load(open(R + "/code/study_days.json"))
CYC = ((0, 18), (0, 21), (1, 0))
def mins(t, d0): return (t - d0).total_seconds() / 60.0
def parse_ts(s): return dt.datetime.strptime(s, "%Y%m%d%H%M" if "-" not in s else "%Y-%m-%d %H:%M")
def env_blocks(day, d0):
    cyc = []
    for off, hh in CYC:
        ymd = (dt.date.fromisoformat(day) + dt.timedelta(days=off)).strftime("%Y%m%d")
        o, la, lo = HX.decode(ymd, f"{hh:02d}")
        B = {k: HX.blockify(v, "max" if k in ("refc", "uh02", "uh25", "stp") else "mean") for k, v in o.items()}
        B["stp_mean"] = HX.blockify(o["stp"], "mean")
        B["lat"] = HX.blockify(la, "mean"); B["lon"] = HX.blockify(lo, "mean")
        t = dt.datetime(int(ymd[:4]), int(ymd[4:6]), int(ymd[6:]), hh) ; B["t_min"] = mins(t, d0 := dt.datetime.fromisoformat(day + "T12:00")) if False else mins(t, dt.datetime.fromisoformat(day + "T12:00"))
        cyc.append(B)
    return cyc
def tornadoes(day, d0, d1):
    y = d0.year; f = glob.glob(f"{RAW}/ncei/StormEvents_details-ftp_v1.0_d{y}_*.csv.gz") + (glob.glob(f"{RAW}/ncei/StormEvents_details-ftp_v1.0_d{d1.year}_*.csv.gz") if d1.year != y else [])
    D = pd.concat([pd.read_csv(x, low_memory=False, usecols=["EVENT_TYPE", "BEGIN_DATE_TIME", "END_DATE_TIME", "CZ_TIMEZONE", "TOR_F_SCALE", "TOR_LENGTH", "TOR_WIDTH", "BEGIN_LAT", "BEGIN_LON", "END_LAT", "END_LON", "STATE", "EVENT_ID"]) for x in f])
    D = D[D.EVENT_TYPE == "Tornado"].dropna(subset=["BEGIN_LAT", "BEGIN_LON"]); out = []
    for _, r in D.iterrows():
        off = int(re.search(r"(-?\d+)", r.CZ_TIMEZONE).group(1)) if isinstance(r.CZ_TIMEZONE, str) else -6
        b = dt.datetime.strptime(r.BEGIN_DATE_TIME, "%d-%b-%y %H:%M:%S"); e = dt.datetime.strptime(r.END_DATE_TIME, "%d-%b-%y %H:%M:%S")
        if b.year > dt.datetime.now().year + 1 or b.year < 1990: b = b.replace(year=b.year - 100); e = e.replace(year=e.year - 100)  # %y pivot guard
        bu = b - dt.timedelta(hours=off); eu = e - dt.timedelta(hours=off)
        if d0 <= bu < d1:
            out.append(dict(id=int(r.EVENT_ID), t0=mins(bu, d0), t1=max(mins(eu, d0), mins(bu, d0)), lat0=r.BEGIN_LAT, lon0=r.BEGIN_LON, lat1=r.END_LAT if np.isfinite(r.END_LAT) else r.BEGIN_LAT,
                            lon1=r.END_LON if np.isfinite(r.END_LON) else r.BEGIN_LON, ef=str(r.TOR_F_SCALE), length=float(r.TOR_LENGTH), width=float(r.TOR_WIDTH), state=r.STATE))
    return out
def lsr(tag, d0):
    D = pd.read_csv(f"{RAW}/iem_lsr/{tag}.csv"); D = D[D.TYPETEXT.isin(["TORNADO", "HAIL", "TSTM WND GST", "TSTM WND DMG", "NON-TSTM WND GST", "NON-TSTM WND DMG"])]
    out = []
    for _, r in D.iterrows():
        t = dt.datetime.strptime(str(r.VALID2), "%Y/%m/%d %H:%M"); k = "tor" if r.TYPETEXT == "TORNADO" else "hail" if r.TYPETEXT == "HAIL" else "wind"
        out.append(dict(kind=k, t=mins(t, d0), lat=float(r.LAT), lon=float(r.LON), mag=None if pd.isna(r.MAG) else float(r.MAG), typ=r.TYPETEXT))
    return out
def warnings(tag, d0, ph="TO"):
    z = zipfile.ZipFile(f"{RAW}/iem_warn/{tag}_{ph}.zip"); nm = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(nm + ".shp")), dbf=io.BytesIO(z.read(nm + ".dbf"))); fn = [f[0] for f in r.fields[1:]]; out = {}
    for sr in r.shapeRecords():
        a = dict(zip(fn, sr.record))
        if a["PHENOM"] != ph or a["SIG"] != "W" or a["GTYPE"] != "P" or not sr.shape.points: continue
        k = (a["WFO"], a["ETN"])
        if k in out and a["STATUS"] != "NEW": continue
        pts = sr.shape.points; poly = Polygon(pts); c = poly.centroid
        out[k] = dict(wfo=a["WFO"], etn=a["ETN"], t0=mins(parse_ts(a["INIT_ISS"] or a["ISSUED"]), d0), t1=mins(parse_ts(a["INIT_EXP"] or a["EXPIRED"]), d0), lon=c.x, lat=c.y, area_km2=float(a["AREA_KM2"] or 0),
                      tag=str(a["TORNTAG"]), poly=[(float(x), float(y)) for x, y in pts])
    return sorted(out.values(), key=lambda x: x["t0"])
def watches(tag, d0):
    z = zipfile.ZipFile(f"{RAW}/iem_watch/{tag}.zip"); nm = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(nm + ".shp")), dbf=io.BytesIO(z.read(nm + ".dbf"))); fn = [f[0] for f in r.fields[1:]]; out = []
    for sr in r.shapeRecords():
        a = dict(zip(fn, sr.record)); p = Polygon(sr.shape.points); c = p.centroid
        out.append(dict(num=int(a["NUM"]), type=a["TYPE"], t0=mins(dt.datetime.strptime(a["ISSUE"], "%Y%m%d%H%M"), d0), t1=mins(dt.datetime.strptime(a["EXPIRE"], "%Y%m%d%H%M"), d0), lon=c.x, lat=c.y,
                        ptor2=a["P_TORTWO"], ptor_ef2=a["P_TOREF2"], pds=bool(a["IS_PDS"]), poly=[(float(x), float(y)) for x, y in sr.shape.points]))
    return out
def outlooks(tag, day, d0):
    out = []
    for f in sorted(glob.glob(f"{RAW}/spc_outlook/{tag}_*.geojson")):
        hhmm = f[-12:-8]; g = json.load(open(f)); iss = dt.datetime.strptime(g["features"][0]["properties"]["ISSUE"], "%Y%m%d%H%M") if g["features"] else None
        cats = []
        for ft in g["features"]:
            p = ft["properties"]; geom = shape(ft["geometry"])
            if p["LABEL"] == "TSTM": continue
            c = geom.centroid; cats.append(dict(label=p["LABEL"], dn=int(p["DN"]), lon=c.x, lat=c.y, area=geom.area, geom=geom.wkt))
        out.append(dict(file=os.path.basename(f), hhmm=hhmm, issue=None if iss is None else mins(iss, d0), cats=cats))
    return out
def mcds(tag, day, d0, d1):
    txt = open(f"{RAW}/spc_text/{tag}_SWOMCD.txt", errors="ignore").read(); parts = re.split(r"\x01|(?=ACUS\d\d KWNS)", txt); out = []
    for p in parts:
        m = re.search(r"Mesoscale Discussion (\d+)", p); v = re.search(r"Valid (\d\d)(\d\d)(\d\d)Z - (\d\d)(\d\d)(\d\d)Z", p)
        if not (m and v): continue
        dd, hh, mm = int(v.group(1)), int(v.group(2)), int(v.group(3))
        for base in (d0, d1):
            if base.day == dd:
                t0 = dt.datetime(base.year, base.month, dd, hh, mm); break
        else: continue
        if not (d0 <= t0 < d1): continue
        ll = re.search(r"LAT\.\.\.LON\s+((?:\d{8}\s*)+)", p); lat = lon = None
        if ll:
            pts = []
            for s in re.findall(r"\d{8}", ll.group(1)):
                la, lo = int(s[:4]) / 100.0, int(s[4:]) / 100.0; lo = lo + 100 if lo < 50 else lo; pts.append((-lo, la))
            c = Polygon(pts).centroid if len(pts) > 2 else None
            if c is not None: lon, lat = c.x, c.y
        body = p[p.index("Areas affected"):] if "Areas affected" in p else p
        body = body.split("LAT...LON")[0]; body = re.sub(r"\s+", " ", body).strip()
        conc = re.search(r"Concerning\.\.\.(.*?)(?=Valid)", p, re.S)
        out.append(dict(num=int(m.group(1)), t0=mins(t0, d0), lon=lon, lat=lat, text=body[:3000], concerning=(conc.group(1).strip() if conc else "")))
    return sorted(out, key=lambda x: x["t0"])
if __name__ == "__main__":
    for e in DAYS:
        day = e["day"]; tag = day.replace("-", ""); d0 = dt.datetime.fromisoformat(day + "T12:00"); d1 = d0 + dt.timedelta(days=1)
        D = dict(meta=e, env=env_blocks(day, d0), tor=tornadoes(day, d0, d1), lsr=lsr(tag, d0), warn_to=warnings(tag, d0, "TO"), warn_sv=warnings(tag, d0, "SV"), watch=watches(tag, d0), outlook=outlooks(tag, day, d0), mcd=mcds(tag, day, d0, d1))
        pickle.dump(D, open(f"{OUT}/day_{e['id']}.pkl", "wb"))
        print(e["id"], day, "tor(NCEI)", len(D["tor"]), "lsr", {k: sum(1 for x in D["lsr"] if x["kind"] == k) for k in ("tor", "hail", "wind")}, "TOR warn", len(D["warn_to"]), "SV warn", len(D["warn_sv"]), "watch", len(D["watch"]), "outlooks", [len(o["cats"]) for o in D["outlook"]], "mcd", len(D["mcd"]), flush=True)
