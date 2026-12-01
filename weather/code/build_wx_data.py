"""Parse the everyday-weather downloads (v2) into out/v2/wx_<window>.pkl. Station-day = convective day (12Z to 12Z UTC) labelled by the date of its 12Z start."""
import sys, os, re, io, json, glob, gzip, pickle, datetime as dt
import numpy as np, pandas as pd
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ling, lz76_c; lz76_c.patch()
R = "/workspace/weather-eco"; RAW = R + "/data/v2/raw"; OUT = R + "/out/v2"; os.makedirs(OUT, exist_ok=True)
M = json.load(open(R + "/code/wx_manifest.json")); ST = M["stations"]; GID = M["ghcn_ids"]
WFO_LL = {"OUN": (-97.44, 35.18), "TOP": (-95.63, 39.07), "MPX": (-93.57, 44.85), "DMX": (-93.72, 41.73), "LSX": (-90.68, 38.70), "MEG": (-89.98, 35.07), "JAN": (-90.08, 32.32), "BMX": (-86.77, 33.17)}  # WFO office locations (public)
KW = ["severe", "tornado", "supercell", "dryline", "cold front", "warm front", "low pressure", "freeze", "frost", "winter weather", "snow", "fog", "heat", "fire weather", "flood", "high wind", "enhanced", "moderate risk", "slight risk", "marginal", "quiet", "dry"]
def ghcn_clim():
    """per station: 1991-2020 day-of-year mean/std of TMAX, TMIN (C) with a +-7 day window; plus daily table for all years."""
    C = {}; T = {}
    for s, g in GID.items():
        d = pd.read_csv(f"{RAW}/ghcn/{g}.csv.gz", header=None, names=["id", "date", "el", "val", "m", "q", "s", "t"], dtype={"date": str}, usecols=range(8), low_memory=False)
        d = d[d.el.isin(["TMAX", "TMIN", "PRCP", "SNOW", "SNWD", "AWND"]) & d.q.isna()]; d["dt"] = pd.to_datetime(d.date, format="%Y%m%d"); T[s] = d
        c = {}
        for el in ("TMAX", "TMIN"):
            x = d[(d.el == el) & d.dt.dt.year.between(1991, 2020)].copy(); x["doy"] = x.dt.dt.dayofyear.clip(upper=365); x["v"] = x.val / 10.0
            mu = np.full(365, np.nan); sd = np.full(365, np.nan)
            for k in range(365):
                dd = (np.abs(((x.doy.values - (k + 1) + 182) % 365) - 182) <= 7); v = x.v.values[dd]
                if len(v) > 50: mu[k] = v.mean(); sd[k] = v.std()
            c[el] = (mu, sd)
        C[s] = c
    return C, T
_GD = {}
def ghcn_day(T, s, day):
    if s not in _GD:
        d = T[s]; d = d[d.date >= "20260101"] if False else d; _GD[s] = {(e, ds): v for e, ds, v in zip(d.el.values, d.date.values, d.val.values)}
    r = {}
    for el, sc in (("TMAX", 0.1), ("TMIN", 0.1), ("PRCP", 0.1), ("SNOW", 1.0), ("AWND", 0.1)):
        v = _GD[s].get((el, pd.Timestamp(day).strftime("%Y%m%d")))
        r[el] = float(v) * sc if v is not None else np.nan
    return r
def ncei_api(win):
    """NCEI Access Data Service daily-summaries (metric: C, mm, m/s) -> {(station_id, 'YYYY-MM-DD'): dict}"""
    f = f"{RAW}/ncei_access/{win}.csv"; d = pd.read_csv(f); out = {}
    for r in d.itertuples(index=False): out[(r.STATION, r.DATE)] = dict(TMAX=r.TMAX, TMIN=r.TMIN, PRCP=r.PRCP, SNOW=r.SNOW, AWND=r.AWND)
    return out
def asos(win):
    d = pd.read_csv(f"{RAW}/asos/{win}.csv", na_values=["M", "T"], low_memory=False); d["t"] = pd.to_datetime(d.valid)
    for c in ("tmpf", "dwpf", "sknt", "gust", "mslp", "alti", "vsby", "p01i", "drct", "relh"): d[c] = pd.to_numeric(d[c], errors="coerce")
    d["slp"] = d.mslp.fillna(d.alti * 33.8639)      # [ADAPTATION] altimeter-based sea-level proxy where METAR/SPECI had no MSLP
    d["cday"] = (d.t - pd.Timedelta(hours=12)).dt.floor("D"); return d
def parse_cli(win, st):
    f = f"{RAW}/cli/{win}_{st}.txt"
    if not os.path.exists(f): return {}
    txt = open(f, errors="ignore").read(); blocks = re.split(r"(?=CDUS\d\d K\w{3} \d{6})", txt); out = {}
    MON = {m: i + 1 for i, m in enumerate(["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"])}
    for b in blocks:
        m = re.search(r"CLIMATE SUMMARY FOR (\w+) (\d+) (\d{4})", b)
        if not m or m.group(1) not in MON: continue
        day = dt.date(int(m.group(3)), MON[m.group(1)], int(m.group(2))); mx = re.search(r"MAXIMUM\s+(-?\d+)\s+(?:\d{3,4} [AP]M|MM)?\s*(-?\d+)?\s+(\d{4})?\s*(-?\d+)?", b)
        mn = re.search(r"MINIMUM\s+(-?\d+)", b); hdr = re.search(r"CDUS\d\d K\w{3} (\d{6})", b); final = "VALID AS OF" in b or "VALID TODAY AS OF 1159 PM" in b or "VALID TODAY AS OF 1100 PM" in b
        rec = dict(tmax=float(mx.group(1)) if mx else np.nan, tmin=float(mn.group(1)) if mn else np.nan, normal_max=float(mx.group(4)) if mx and mx.group(4) else np.nan, issued=hdr.group(1))
        out.setdefault(day, []).append(rec)
    return {k: sorted(v, key=lambda r: r["issued"])[-1] for k, v in out.items()}
def afd(win, wfo, start, end):
    f = f"{RAW}/afd/{win}_{wfo}.txt"; txt = open(f, errors="ignore").read(); blocks = re.split(r"(?=FXUS\d\d K\w{3} \d{6})", txt); out = []
    for b in blocks:
        h = re.match(r"FXUS\d\d K(\w{3}) (\d\d)(\d\d)(\d\d)", b)
        if not h or h.group(1) != wfo: continue
        dd, hh, mm = int(h.group(2)), int(h.group(3)), int(h.group(4)); s0 = dt.date.fromisoformat(start)
        for k in range(-1, 12):
            c = s0 + dt.timedelta(days=k)
            if c.day == dd: t = dt.datetime(c.year, c.month, dd, hh, mm); break
        else: continue
        body = b.split("\n", 3)[3] if b.count("\n") > 3 else b; body = re.sub(r"\s+", " ", body).strip()
        out.append(dict(wfo=wfo, t=t, text=body))
    return out
def hrrr_sfc(win, centre):
    import pygrib
    f = f"{RAW}/hrrr_sfc/{centre.replace('-', '')}_t18z_f00.grib2"; g = pygrib.open(f); F = {}
    for m in g: F[m.shortName] = np.ma.filled(m.values, np.nan).astype("f4"); la, lo = m.latlons()
    lo = np.where(lo > 180, lo - 360, lo); res = {}
    for s in ST:
        lo0, la0 = M["coords"][s]; k = np.unravel_index(np.nanargmin((la - la0) ** 2 + ((lo - lo0) * np.cos(np.radians(la0))) ** 2), la.shape)
        res[s] = dict(t2_f=(float(F["2t"][k]) - 273.15) * 9 / 5 + 32, td2_f=(float(F["2d"][k]) - 273.15) * 9 / 5 + 32, u10=float(F["10u"][k]), v10=float(F["10v"][k]), mslp=float(F["mslma"][k]) / 100.0)
    return res
if __name__ == "__main__":
    CL, GT = ghcn_clim(); pickle.dump(CL, open(OUT + "/clim_ghcn.pkl", "wb"))
    import time; T0 = time.time()
    for w in M["windows"]:
        c0 = dt.date.fromisoformat(w["centre"]); days = [c0 + dt.timedelta(days=k) for k in range(-7, 2)]; A = asos(w["id"]); rows = []
        NA = ncei_api(w["id"]); hr = hrrr_sfc(w["id"], w["centre"]); cli = {s: parse_cli(w["id"], s) for s in ST} if w["role"] in ("event", "control") else {}
        for s in ST:
            a = A[A.station == s]
            for day in days:
                x = a[a.cday == pd.Timestamp(day)]; g = ghcn_day(GT, s, day); doy = min(365, pd.Timestamp(day).dayofyear)
                aft = x[(x.t.dt.hour >= 18) | (x.t.dt.hour == 0) & (x.t.dt.minute == 0)]; aft = x[(x.t >= pd.Timestamp(day) + pd.Timedelta(hours=18)) & (x.t <= pd.Timestamp(day) + pd.Timedelta(hours=24))]
                mu, sd = CL[s]["TMAX"]; mun, sdn = CL[s]["TMIN"]
                rec = dict(win=w["id"], st=s, day=str(day), lon=M["coords"][s][0], lat=M["coords"][s][1], region=M["regions"][s], n_obs=len(x),
                           asos_tmax=(x.tmpf.max() - 32) * 5 / 9 if x.tmpf.notna().any() else np.nan, asos_tmin=(x.tmpf.min() - 32) * 5 / 9 if x.tmpf.notna().any() else np.nan,
                           t_aft=(aft.tmpf.mean() - 32) * 5 / 9 if aft.tmpf.notna().any() else np.nan, td_aft=(aft.dwpf.mean() - 32) * 5 / 9 if aft.dwpf.notna().any() else np.nan,
                           slp_aft=aft.slp.mean(), slp_min=x.slp.min(), wind_mean_kt=x.sknt.mean(), gust_max_kt=max(x.gust.max() if x.gust.notna().any() else 0, x.sknt.max() if x.sknt.notna().any() else 0), vsby_min=x.vsby.min(), p_sum_in=x.p01i.sum(),
                           ghcn_tmax=g["TMAX"], ghcn_tmin=g["TMIN"], ghcn_prcp=g["PRCP"], ghcn_snow=g["SNOW"], ghcn_awnd=g["AWND"], clim_tmax=float(mu[doy - 1]), clim_tmax_sd=float(sd[doy - 1]), clim_tmin=float(mun[doy - 1]))
                na = NA.get((GID[s], str(day)), {})
                for el in ("TMAX", "TMIN", "PRCP", "SNOW", "AWND"): v = na.get(el, np.nan); rec["ncei_" + el.lower()] = float(v) if v is not None and np.isfinite(v) else np.nan
                tm = rec["ghcn_tmax"] if np.isfinite(rec["ghcn_tmax"]) else rec["ncei_tmax"]; rec["daily_src"] = "ghcn_pds" if np.isfinite(rec["ghcn_tmax"]) else ("ncei_api" if np.isfinite(rec["ncei_tmax"]) else "asos")
                rec["tmax_anom"] = tm - rec["clim_tmax"] if np.isfinite(tm) else rec["asos_tmax"] - rec["clim_tmax"]
                rec["tmax_z"] = rec["tmax_anom"] / rec["clim_tmax_sd"] if rec["clim_tmax_sd"] else np.nan
                c = cli.get(s, {}).get(day)
                rec["cli_tmax_c"] = (c["tmax"] - 32) * 5 / 9 if c and np.isfinite(c["tmax"]) else np.nan; rec["cli_norm_max_c"] = (c["normal_max"] - 32) * 5 / 9 if c and np.isfinite(c["normal_max"]) else np.nan
                if day == c0: h = hr[s]; rec.update({f"hrrr_{k}": v for k, v in h.items()}); aa = x[(x.t >= pd.Timestamp(day) + pd.Timedelta(hours=17, minutes=30)) & (x.t <= pd.Timestamp(day) + pd.Timedelta(hours=18, minutes=30))]; rec["asos18_t_f"] = aa.tmpf.mean(); rec["asos18_td_f"] = aa.dwpf.mean(); rec["asos18_slp"] = aa.slp.mean()
                rows.append(rec)
        # hourly series (for figures)
        afds = []
        for o in M["wfos"]:
            for r in afd(w["id"], o, w["start"], w["end"]): afds.append(r)
        # pick the AFD nearest 10Z of each convective day per WFO
        pick = []
        for o in M["wfos"]:
            for day in days:
                tgt = dt.datetime(day.year, day.month, day.day, 10) + dt.timedelta(days=1)   # convective day D runs 12Z D .. 12Z D+1; morning package of D+1 closes the day; use the D 10Z package for 'day-of' text
                tgt = dt.datetime(day.year, day.month, day.day, 10)
                c = [r for r in afds if r["wfo"] == o and abs((r["t"] - tgt).total_seconds()) <= 4 * 3600]
                if c:
                    r = min(c, key=lambda r: abs((r["t"] - tgt).total_seconds())); s = ling.stats(r["text"][:20000]); low = r["text"].lower()
                    pick.append(dict(wfo=o, day=str(day), t=r["t"].isoformat(), lon=WFO_LL[o][0], lat=WFO_LL[o][1], text=r["text"][:2500], nchar=len(r["text"]), bits=s["bits"], rho_Z=s["rho_Z"], rho_R=s["rho_R"], LZn=s["LZn"], kw={k: low.count(k) for k in KW}))
        D = dict(meta=w, st=pd.DataFrame(rows), afd=pick, n_afd_all=len(afds), hours=A[["station", "t", "tmpf", "dwpf", "slp", "sknt", "gust"]].copy())
        pickle.dump(D, open(f"{OUT}/wx_{w['id']}.pkl", "wb")); print(round(time.time()-T0), w["id"], len(rows), "afd nodes", len(pick), "asos rows", len(A), flush=True)
