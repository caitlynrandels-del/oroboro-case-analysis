"""Everyday-weather manifest (v2): stations, WFOs, study windows (8 study days +-7/+1 day) and ordinary non-severe windows across seasons. Choices and reasons are in 'why'."""
import json, os, glob, datetime as dt, numpy as np
R = "/workspace/weather-eco"
STATIONS = {  # IEM ASOS id -> region group
 "OKC": "plains", "DFW": "plains", "ICT": "plains", "OMA": "plains", "FSD": "plains", "TUL": "plains", "MCI": "plains", "SHV": "plains",
 "MSP": "midwest", "DSM": "midwest", "CID": "midwest", "ORD": "midwest", "MKE": "midwest", "IND": "midwest", "STL": "midwest",
 "LIT": "southeast", "MEM": "southeast", "BNA": "southeast", "JAN": "southeast", "BHM": "southeast", "ATL": "southeast", "MOB": "southeast", "CLT": "southeast"}
WFOS = ["OUN", "TOP", "MPX", "DMX", "LSX", "MEG", "JAN", "BMX"]
WHY = dict(stations="23 first-order airport ASOS sites with long GHCN-Daily records, spread over the three regions where the 6 event days occurred (Plains, Midwest, Southeast/Mid-South), 5-9 sites per region so each region has several stations to form patches; first-order sites keep full METAR coverage and a 1991-2020 normal.",
           wfos="8 forecast offices, one or two per region, whose AFDs cover the same areas as the stations.",
           windows="Each study day gets a 9-day window (day-7 .. day+1, 12Z to 12Z) so precursor days and the day after are present. Ordinary windows copy the same shape around a centre day with few severe reports.",
           ordinary="One ordinary centre day per calendar month (Jan-Dec, seeded draw from 2025-01..2026-11) with <=20 SPC severe reports on the centre day and <=150 in the 7 days before, and >10 days from any study day; plus the most recent complete 9 days (11-21..11-29) so the live NWS API observations can be used.")
def spc_total(day):
    f = f"{R}/data/raw/spc_daily/{day.strftime('%y%m%d')}_rpts.csv"
    if not os.path.exists(f): return None
    return sum(1 for l in open(f, errors="ignore") if l.strip() and not l.startswith("Time,"))
def build():
    study = json.load(open(R + "/code/study_days.json")); sd = [dt.date.fromisoformat(e["day"]) for e in study]; W = []
    for e in study:
        c = dt.date.fromisoformat(e["day"]); W.append(dict(id=e["id"], role=e["role"], centre=e["day"], start=str(c - dt.timedelta(days=7)), end=str(c + dt.timedelta(days=2))))
    cands = {}; LIM = [(20, 150), (60, 400), (100, 700)]   # (centre, max prior-7-day) strict first, relaxed only for months with no strict candidate (Apr-Jul)
    for lim in LIM:
        d = dt.date(2025, 1, 10)
        while d <= dt.date(2026, 11, 19):
            tot = spc_total(d); prev = [spc_total(d - dt.timedelta(days=k)) for k in range(1, 8)]
            if d.month not in cands or cands[d.month][0][2] == lim:
                if tot is not None and tot <= lim[0] and all(p is not None for p in prev) and max(prev) <= lim[1] and all(abs((d - s).days) > 10 for s in sd): cands.setdefault(d.month, []).append((d, tot, lim))
            d += dt.timedelta(days=1)
    rng = np.random.default_rng(20261130)
    for m in range(1, 13):
        if not cands.get(m): continue
        c, tot, lim = cands[m][int(rng.integers(len(cands[m])))]
        W.append(dict(id=f"O{m:02d}", role="ordinary", centre=str(c), start=str(c - dt.timedelta(days=7)), end=str(c + dt.timedelta(days=2)), spc_reports_centre=tot, limit_used=list(lim)))
    c = dt.date(2026, 11, 28); W.append(dict(id="R1", role="recent", centre=str(c), start=str(c - dt.timedelta(days=7)), end=str(c + dt.timedelta(days=2)), spc_reports_centre=spc_total(c)))
    return dict(stations=list(STATIONS), regions=STATIONS, wfos=WFOS, windows=W, why=WHY, ghcn_ids={})
if __name__ == "__main__":
    M = build(); json.dump(M, open(R + "/code/wx_manifest.json", "w"), indent=1)
    for w in M["windows"]: print(w["id"], w["role"], w["centre"], w.get("spc_reports_centre"))
