import sys, os, csv, io, json, datetime as dt, collections
sys.path.insert(0, os.path.dirname(__file__)); import launcher as L
from concurrent.futures import ThreadPoolExecutor
R = L.ROOT
# 1) SVRGIS/WCM 2016-2024 by convective day
cnt = collections.Counter(); sig = collections.Counter()
for r in csv.DictReader(open(R + "/data/raw/svrgis_torn_1950_2024.csv")):
    if int(r["yr"]) < 2016: continue
    h, m, s = map(int, r["time"].split(":")); t = dt.datetime.strptime(r["date"], "%Y-%m-%d") + dt.timedelta(hours=h, minutes=m)
    utc = t + dt.timedelta(hours=6) if r["tz"] == "3" else t
    cd = (utc - dt.timedelta(hours=12)).date()
    cnt[cd] += 1
    if int(r["mag"]) >= 2: sig[cd] += 1
# 2) SPC daily reports 2025-01-01..2026-11-29 (not in SVRGIS file)
days = [dt.date(2025, 1, 1) + dt.timedelta(d) for d in range((dt.date(2026, 11, 29) - dt.date(2025, 1, 1)).days + 1)]
def get(d):
    u = f"https://www.spc.noaa.gov/climo/reports/{d:%y%m%d}_rpts.csv"
    b = L.fetch(u, reg=False, retries=1, timeout=30)
    return d, b
ok = bad = 0; ext = {}
with ThreadPoolExecutor(12) as ex:
    for d, b in ex.map(get, days):
        if b is None: bad += 1; continue
        ok += 1; txt = b.decode(errors="ignore"); sec = txt.split("Time,Speed")[0]
        n = max(0, sec.count("\n") - 1); ext[d] = n
        os.makedirs(R + "/data/raw/spc_daily", exist_ok=True); open(R + f"/data/raw/spc_daily/{d:%y%m%d}_rpts.csv", "w").write(txt)
L.log(dict(source="SPC daily storm reports archive", url="https://www.spc.noaa.gov/climo/reports/YYMMDD_rpts.csv", purpose="2025-01-01..2026-11-29 daily files (batch, one line)", ok=ok > 0, status=200, bytes=0, secs=0, type="csv", error=f"{bad} of {ok+bad} days missing", saved="data/raw/spc_daily/"))
for d, n in ext.items(): cnt[d] = n
top = sorted(cnt.items(), key=lambda x: -x[1])[:25]
for d, n in top: print(d, n, sig.get(d, ""))
json.dump({str(d): n for d, n in cnt.items()}, open(R + "/data/tornado_counts_by_convective_day.json", "w"))
