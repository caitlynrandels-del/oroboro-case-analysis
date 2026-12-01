"""HRRR GRIB2 byte-range subsets from the AWS Open Data bucket noaa-hrrr-bdp-pds (public, anonymous) via .idx, plus one NOMADS live subset."""
import sys, os, json, datetime as dt
sys.path.insert(0, os.path.dirname(__file__)); import launcher as L
from concurrent.futures import ThreadPoolExecutor
R = L.ROOT
EVENTS = json.load(open(R + "/code/study_days.json"))
AWS = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{ymd}/conus/hrrr.t{hh}z.wrfsfcf{ff}.grib2"
F00 = [("CAPE", "180-0 mb"), ("CIN", "180-0 mb"), ("CAPE", "surface"), ("CIN", "surface"), ("HGT", "level of adiabatic condensation"),
       ("HLCY", "3000-0 m"), ("HLCY", "1000-0 m"), ("VUCSH", "0-6000 m"), ("VVCSH", "0-6000 m"), ("VUCSH", "0-1000 m"), ("VVCSH", "0-1000 m"), ("REFC", "entire atmosphere")]
F01 = [("MXUPHL", "5000-2000 m"), ("MXUPHL", "2000-0 m"), ("MAXREF", "1000 m")]
def job(a):
    day, cyc = a  # day 'YYYY-MM-DD' convective day; cyc = (offset_days, hour)
    d0 = dt.date.fromisoformat(day) + dt.timedelta(days=cyc[0]); ymd = d0.strftime("%Y%m%d"); hh = f"{cyc[1]:02d}"
    out = []
    for ff, want in (("00", F00), ("01", F01)):
        dest = f"{R}/data/raw/hrrr/{ymd}_t{hh}z_f{ff}.grib2"
        if os.path.exists(dest): out.append((ymd, hh, ff, "cached")); continue
        sel = L.idx_subset(AWS.format(ymd=ymd, hh=hh, ff=ff), want, dest, "HRRR AWS noaa-hrrr-bdp-pds", f"HRRR {ymd} {hh}Z f{ff} subset for {day}")
        out.append((ymd, hh, ff, None if sel is None else len(sel)))
    return out
if __name__ == "__main__":
    jobs = [(e["day"], c) for e in EVENTS for c in ((0, 18), (0, 21), (1, 0))]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(job, jobs): print(r, flush=True)
