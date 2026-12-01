"""Part 1 of the v2 analysis: data-level (no tank). Precursors, discrimination, season clusters, cross-source contradictions. Exploratory; n_event = 6 windows.
Rules in code/prereg_v2.json. Writes out/v2/data_metrics.json and out/v2/station_days.pkl."""
import sys, os, json, glob, pickle, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as BC
R = "/workspace/weather-eco"; OUT = R + "/out/v2"; M = json.load(open(R + "/code/wx_manifest.json")); WIN = {w["id"]: w for w in M["windows"]}
EVENTS = ["E1", "E2", "E3", "E4", "E5", "E6"]; NONEV = [w for w in WIN if w not in EVENTS]; SPRING = ["O03", "O04", "O05", "O06", "C2"]
rng = np.random.default_rng(20261130)
def load():
    S = []; A = []
    for w in WIN:
        W = pickle.load(open(f"{OUT}/wx_{w}.pkl", "rb")); s = W["st"].copy(); s["role"] = W["meta"]["role"]; s["k"] = (pd.to_datetime(s.day) - pd.Timestamp(W["meta"]["centre"])).dt.days; S.append(s)
        for a in W["afd"]: a = dict(a); a["win"] = w; a["role"] = W["meta"]["role"]; a["k"] = (pd.Timestamp(a["day"]) - pd.Timestamp(W["meta"]["centre"])).days; A.append(a)
    return pd.concat(S, ignore_index=True), pd.DataFrame(A)
def affected(S):
    """event windows: stations within 300 km of any NCEI tornado-cluster node of the severe case on day D (prereg); others: all."""
    aff = {}
    for w in WIN:
        sts = S[S.win == w].drop_duplicates("st")
        if w in EVENTS:
            c = BC.build_case(BC.load_day(w), {}, seed=0); T = [n for n in c.node.values() if n["dom"] == "tor"]
            aff[w] = sorted(r.st for r in sts.itertuples() if min(BC.hav_km(r.lon, r.lat, n["lon"], n["lat"]) for n in T) <= 300)
        else: aff[w] = sorted(sts.st)
    return aff
def win_series(S, aff, feats, all_st=False):
    """window x k table of station means (affected stations)."""
    out = {}
    for w in WIN:
        s = S[S.win == w]; s = s if all_st else s[s.st.isin(aff[w])]
        out[w] = s.groupby("k")[feats].mean()
    return out
def perm_test(a, b, n=5000):
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]; d0 = a.mean() - b.mean(); allv = np.concatenate([a, b]); c = 0
    for _ in range(n):
        p = rng.permutation(allv); c += abs(p[:len(a)].mean() - p[len(a):].mean()) >= abs(d0)
    sd = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) if len(a) > 1 and len(b) > 1 else np.nan
    bs = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(2000)]
    return dict(diff=float(d0), p=float((c + 1) / (n + 1)), lo=float(np.percentile(bs, 5)), hi=float(np.percentile(bs, 95)), d=float(d0 / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)) if len(a) > 1 else np.nan, n_a=len(a), n_b=len(b))
def auc(y, s):
    y = np.asarray(y); s = np.asarray(s, float); ok = np.isfinite(s); y = y[ok]; s = s[ok]; P = s[y == 1]; N = s[y == 0]
    if len(P) == 0 or len(N) == 0: return np.nan
    return float(((P[:, None] > N[None, :]).sum() + 0.5 * (P[:, None] == N[None, :]).sum()) / (len(P) * len(N)))
def main():
    S, A = load(); aff = affected(S); S.to_pickle(OUT + "/station_days.pkl"); A.drop(columns=["text"]).to_pickle(OUT + "/afd_table.pkl"); R_ = {}
    R_["affected"] = {w: len(v) for w, v in aff.items()}; R_["affected_list"] = {w: aff[w] for w in EVENTS}
    S["diur"] = S.asos_tmax - S.asos_tmin
    feats = ["tmax_z", "td_aft", "slp_aft", "diur", "t_aft", "wind_mean_kt", "gust_max_kt"]
    ws = win_series(S, aff, feats); wsa = win_series(S, aff, feats, all_st=True)
    # trend features relative to each window's own D-7..D-5 mean (removes the seasonal level of td/slp, which has no climatology here)
    def rel(ws_, f):
        o = {}
        for w, t in ws_.items(): o[w] = t[f] - t.loc[-7:-5, f].mean()
        return pd.DataFrame(o).T
    REL = {f: rel(ws, f) for f in ("td_aft", "slp_aft", "t_aft")}; REL["tmax_z"] = pd.DataFrame({w: t["tmax_z"] for w, t in ws.items()}).T
    REL["diur"] = pd.DataFrame({w: t["diur"] for w, t in ws.items()}).T
    # D-1 -> D change features
    prec = {}
    ks = [-7, -6, -5, -4, -3, -2, -1, 0, 1]
    for f, tab in REL.items():
        prec[f] = {}
        for k in ks:
            ev = tab.loc[EVENTS, k].values; no = tab.loc[NONEV, k].values; sp = tab.loc[SPRING, k].values
            prec[f][k] = dict(event=float(np.nanmean(ev)), nonevent=float(np.nanmean(no)), spring=float(np.nanmean(sp)), vs_all=perm_test(ev, no, 3000), vs_spring=perm_test(ev, sp, 3000))
    R_["precursor"] = prec
    # window-level summary scores at D and trends
    sc = {}
    for w in WIN:
        t = ws[w]; sc[w] = dict(tz0=t.tmax_z.get(0), tz_m1=t.tmax_z.get(-1), td0=t.td_aft.get(0), dtd_3_0=t.td_aft.get(0) - t.td_aft.loc[-3:-2].mean(), dslp_1_0=t.slp_aft.get(0) - t.slp_aft.get(-1), dslp_3_0=t.slp_aft.get(0) - t.slp_aft.loc[-3:-2].mean(), diur0=t.diur.get(0), gust0=t.gust_max_kt.get(0),
                                dt_3_0=t.t_aft.get(0) - t.t_aft.loc[-3:-2].mean(), month=int(WIN[w]["centre"][5:7]), role=WIN[w]["role"], y=int(w in EVENTS))
    SC = pd.DataFrame(sc).T; SC.to_pickle(OUT + "/window_scores.pkl")
    y = SC.y.astype(int).values; disc = {}
    # sign chosen in advance from known meteorology (warm, moist, falling pressure): tz0, td0, dtd_3_0 higher => event; dslp_1_0 lower => event; dt_3_0 higher => event
    SIGN = dict(tz0=1, td0=1, dtd_3_0=1, dslp_1_0=-1, dslp_3_0=-1, dt_3_0=1, gust0=1, diur0=1)
    for f, sg in SIGN.items():
        s = SC[f].astype(float).values * sg; a = auc(y, s); null = [auc(rng.permutation(y), s) for _ in range(3000)]
        disc[f] = dict(auc=a, p_perm=float(np.mean(np.array(null) >= a)), n_event=int(y.sum()), n_non=int((1 - y).sum()))
    season = np.isin(SC.month.astype(int).values, [3, 4, 5, 6]).astype(float); disc["season_only_MarJun"] = dict(auc=auc(y, season), p_perm=float(np.mean([auc(rng.permutation(y), season) >= auc(y, season) for _ in range(3000)])), n_event=int(y.sum()), n_non=int((1 - y).sum()))
    # leave-one-window-out: z-score the 3 declared features (tz0, td0, dtd_3_0) vs training windows, sum, AUC of held-out scores
    X = SC[["tz0", "td0", "dtd_3_0"]].astype(float).values; loo = np.zeros(len(SC))
    for i in range(len(SC)):
        tr = np.arange(len(SC)) != i; mu = X[tr].mean(0); sd = X[tr].std(0); loo[i] = ((X[i] - mu) / sd).sum()
    disc["combined_LOO_tz0_td0_dtd"] = dict(auc=auc(y, loo), p_perm=float(np.mean([auc(rng.permutation(y), loo) >= auc(y, loo) for _ in range(3000)])), n_event=int(y.sum()), n_non=int((1 - y).sum()))
    # same within spring-only subset (events E1,E3,E4,E5,E6 are Mar-Apr; spring non-events)
    sub = SC[SC.month.astype(int).isin([3, 4, 5, 6])]; ys = sub.y.astype(int).values
    for f in ("tz0", "td0", "dtd_3_0", "dslp_1_0"):
        a = auc(ys, sub[f].astype(float).values * SIGN[f]); disc[f + "_spring_subset"] = dict(auc=a, n_event=int(ys.sum()), n_non=int((1 - ys).sum()))
    R_["discrimination"] = disc; R_["window_scores"] = SC.astype(float, errors="ignore").to_dict("index")
    # all-station sensitivity
    R_["sensitivity_all_stations"] = {f: {k: dict(event=float(np.nanmean([wsa[w][f].get(k, np.nan) - (wsa[w][f].loc[-7:-5].mean() if f in ("td_aft", "slp_aft") else 0) for w in EVENTS])), nonevent=float(np.nanmean([wsa[w][f].get(k, np.nan) - (wsa[w][f].loc[-7:-5].mean() if f in ("td_aft", "slp_aft") else 0) for w in NONEV]))) for k in (-3, -1, 0)} for f in ("tmax_z", "td_aft", "slp_aft")}
    # --- next-day Tmax: baselines (tank predictor added in part 2) ---
    S = S.sort_values(["win", "st", "k"]); rows = []
    for w in WIN:
        s = S[S.win == w]
        for k in range(-7, 1):
            a = s[s.k == k].set_index("st"); b = s[s.k == k + 1].set_index("st")
            for st_ in a.index.intersection(b.index):
                if not (np.isfinite(a.tmax_anom[st_]) and np.isfinite(b.tmax_anom[st_])): continue
                d = [BC.hav_km(a.lon[st_], a.lat[st_], a.lon[o], a.lat[o]) for o in a.index]; nb = [o for o, dd in zip(a.index, d) if dd <= 250 and np.isfinite(a.tmax_anom[o])]
                rows.append(dict(win=w, st=st_, k=k, y=b.tmax_anom[st_], clim=0.0, pers=a.tmax_anom[st_], nbr=float(np.mean([a.tmax_anom[o] for o in nb])), sd=b.clim_tmax_sd[st_], role=WIN[w]["role"]))
    ND = pd.DataFrame(rows); ND.to_pickle(OUT + "/nextday_base.pkl")
    def skill(df, col):
        mse = ((df[col] - df.y) ** 2).mean(); m0 = (df.clim - df.y).pow(2).mean(); return float(1 - mse / m0), float((df[col] - df.y).abs().mean())
    nd = {c: dict(zip(("mse_skill", "mae_C"), skill(ND, c))) for c in ("clim", "pers", "nbr")}
    bs = {c: [] for c in ("pers", "nbr")}; wl = list(WIN)
    for _ in range(1000):
        pick = rng.choice(wl, len(wl)); df = pd.concat([ND[ND.win == w] for w in pick]); [bs[c].append(skill(df, c)[0]) for c in bs]
    for c in bs: nd[c]["ci90"] = [float(np.percentile(bs[c], 5)), float(np.percentile(bs[c], 95))]
    nd["n_pairs"] = int(len(ND)); R_["nextday_baselines"] = nd
    # --- seasonal clusters (window-level) ---
    from scipy.cluster.hierarchy import linkage, fcluster, dendrogram
    F = pd.DataFrame({w: dict(tz=ws[w].tmax_z.mean(), td=ws[w].td_aft.mean(), diur=ws[w].diur.mean(), t=ws[w].t_aft.mean(), wind=ws[w].wind_mean_kt.mean(), slp=ws[w].slp_aft.mean(), tzsd=ws[w].tmax_z.std()) for w in WIN}).T
    Z = (F - F.mean()) / F.std(); L = linkage(Z.values, "ward"); lab = fcluster(L, 4, "maxclust"); F["cluster"] = lab; F["month"] = [int(WIN[w]["centre"][5:7]) for w in F.index]
    seas = lambda m: {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM", 6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"}[m]
    F["season"] = [seas(m) for m in F.month]; from sklearn.metrics import adjusted_rand_score as ari
    R_["season_clusters"] = dict(members={int(c): list(F.index[F.cluster == c]) for c in np.unique(lab)}, ari_vs_season=float(ari(F.season, F.cluster)), ari_vs_role=float(ari(F.index.map(lambda w: WIN[w]["role"]), F.cluster)), features=F.round(2).to_dict("index"))
    F.to_pickle(OUT + "/window_features.pkl"); pickle.dump(L, open(OUT + "/linkage.pkl", "wb"))
    # --- cross-source contradictions ---
    x = {}
    def cmp(a, b, name):
        d = (S[a] - S[b]).dropna(); x[name] = dict(n=int(len(d)), mean=float(d.mean()), mad=float(d.abs().mean()), frac_gt2C=float((d.abs() > 2).mean()), p95=float(d.abs().quantile(0.95))) if len(d) else dict(n=0)
    S["daily_tmax"] = S.ghcn_tmax.fillna(S.ncei_tmax)
    cmp("asos_tmax", "ghcn_tmax", "ASOS 12Z-12Z max vs GHCN-pds TMAX"); cmp("asos_tmax", "ncei_tmax", "ASOS 12Z-12Z max vs NCEI API TMAX"); cmp("ghcn_tmax", "ncei_tmax", "GHCN-pds vs NCEI API TMAX"); cmp("asos_tmax", "cli_tmax_c", "ASOS 12Z-12Z max vs NWS CLI max"); cmp("daily_tmax", "cli_tmax_c", "GHCN/NCEI TMAX vs NWS CLI max")
    S["hrrr_t2"] = (S.hrrr_t2_f - 32) * 5 / 9; S["a18t"] = (S.asos18_t_f - 32) * 5 / 9; S["hrrr_td2"] = (S.hrrr_td2_f - 32) * 5 / 9; S["a18td"] = (S.asos18_td_f - 32) * 5 / 9
    cmp("hrrr_t2", "a18t", "HRRR f00 2 m T vs ASOS 18Z (C)"); cmp("hrrr_td2", "a18td", "HRRR f00 2 m Td vs ASOS 18Z (C)"); cmp("hrrr_mslp", "asos18_slp", "HRRR f00 MSLP vs ASOS 18Z (hPa)")
    # NWS API vs ASOS (R1)
    nws = []; H = pickle.load(open(f"{OUT}/wx_R1.pkl", "rb"))["hours"]
    for f in glob.glob(R + "/data/v2/raw/nws_obs/R1_K*.json"):
        st_ = os.path.basename(f)[4:-5]; d = json.load(open(f)); a = H[H.station == st_].copy(); a["t"] = pd.to_datetime(a.t).dt.tz_localize("UTC"); a = a.set_index("t").sort_index()
        for ft in d.get("features", []):
            p = ft["properties"]; v = p["temperature"]["value"]
            if v is None: continue
            t = pd.Timestamp(p["timestamp"]); i = a.index.get_indexer([t], method="nearest")[0]
            if abs((a.index[i] - t).total_seconds()) <= 600 and np.isfinite(a.tmpf.iloc[i]): nws.append(dict(st=st_, d=v - (a.tmpf.iloc[i] - 32) * 5 / 9, dtd=(p["dewpoint"]["value"] - (a.dwpf.iloc[i] - 32) * 5 / 9) if p["dewpoint"]["value"] is not None and np.isfinite(a.dwpf.iloc[i]) else np.nan))
    N_ = pd.DataFrame(nws); x["NWS API temperature vs IEM ASOS (R1, <=10 min apart, C)"] = dict(n=int(len(N_)), mean=float(N_.d.mean()), mad=float(N_.d.abs().mean()), frac_gt2C=float((N_.d.abs() > 2).mean()), p95=float(N_.d.abs().quantile(0.95))) if len(N_) else dict(n=0)
    x["NWS API dewpoint vs IEM ASOS (R1, C)"] = dict(n=int(N_.dtd.notna().sum()), mean=float(N_.dtd.mean()), mad=float(N_.dtd.abs().mean()), frac_gt2C=float((N_.dtd.abs() > 2).mean())) if len(N_) else dict(n=0)
    # --- selection-bias control: non-event windows scored on random contiguous station patches of event-like size (event sets are chosen where tornadoes occurred = conditioning on the outcome) ---
    nev = [len(aff[w]) for w in EVENTS]; coords = S.drop_duplicates("st").set_index("st")[["lon", "lat"]]
    def wfeat(w, sts):
        t = S[(S.win == w) & S.st.isin(sts)].groupby("k")[["tmax_z", "td_aft", "slp_aft", "gust_max_kt"]].mean()
        return dict(tz0=t.tmax_z.get(0), dtd_3_0=t.td_aft.get(0) - t.td_aft.loc[-3:-2].mean(), dslp_1_0=t.slp_aft.get(0) - t.slp_aft.get(-1), gust0=t.gust_max_kt.get(0))
    evf = pd.DataFrame({w: wfeat(w, aff[w]) for w in EVENTS}).T; res = {f: [] for f in ("tz0", "dtd_3_0", "dslp_1_0", "gust0")}; allf = {}
    for d in range(200):
        rows = {}
        for w in NONEV:
            c0 = rng.choice(coords.index); n = int(rng.choice(nev)); dd = sorted(coords.index, key=lambda o: BC.hav_km(coords.lon[c0], coords.lat[c0], coords.lon[o], coords.lat[o]))[:n]; rows[w] = wfeat(w, dd)
        nf = pd.DataFrame(rows).T
        for f, sg in (("tz0", 1), ("dtd_3_0", 1), ("dslp_1_0", -1), ("gust0", 1)): res[f].append(auc(np.r_[np.ones(6), np.zeros(len(nf))], np.r_[evf[f].values, nf[f].values] * sg))
    R_["selection_control_random_patches"] = {f: dict(auc_median=float(np.median(v)), lo5=float(np.percentile(v, 5)), hi95=float(np.percentile(v, 95))) for f, v in res.items()}
    alls = pd.DataFrame({w: wfeat(w, list(coords.index)) for w in WIN}).T
    R_["discrimination_all_stations"] = {f: auc(y, alls[f].astype(float).values * sg) for f, sg in (("tz0", 1), ("dtd_3_0", 1), ("dslp_1_0", -1), ("gust0", 1))}
    R_["cross_source"] = x; S.to_pickle(OUT + "/station_days.pkl")
    # AFD keywords by season group and role
    A["season"] = [seas(int(WIN[w]["centre"][5:7])) for w in A.win]; kws = list(A.iloc[0].kw.keys()); K = pd.DataFrame([{**{k: v / max(1, r.nchar) * 1000 for k, v in r.kw.items()}, "season": r.season, "role": r.role, "k": r.k, "win": r.win, "rho_Z": r.rho_Z, "LZn": r.LZn, "nchar": r.nchar} for r in A.itertuples()])
    R_["afd_kw_by_season"] = K.groupby("season")[["severe", "tornado", "supercell", "dryline", "cold front", "snow", "freeze", "fog", "heat", "fire weather", "quiet"]].mean().round(3).to_dict("index")
    R_["afd_kw_event_vs_non"] = {k: perm_test(K[(K.role == "event") & (K.k.between(-1, 0))][k].values, K[(K.role != "event") & (K.k.between(-1, 0))][k].values, 2000) for k in ("severe", "tornado", "supercell", "dryline", "enhanced", "slight risk", "moderate risk", "marginal")}
    R_["afd_kw_event_vs_spring_non"] = {k: perm_test(K[(K.role == "event") & (K.k.between(-1, 0))][k].values, K[K.win.isin(SPRING) & (K.k.between(-1, 0))][k].values, 2000) for k in ("severe", "tornado", "supercell", "dryline", "enhanced", "slight risk", "moderate risk", "marginal")}
    R_["afd_binary"] = {"by_role": K.groupby("role")[["rho_Z", "LZn", "nchar"]].mean().round(4).to_dict("index"), "by_season": K.groupby("season")[["rho_Z", "LZn", "nchar"]].mean().round(4).to_dict("index"),
                        "event_vs_non_rhoZ_D-1_D": perm_test(K[(K.role == "event") & (K.k.between(-1, 0))].rho_Z.values, K[(K.role != "event") & (K.k.between(-1, 0))].rho_Z.values, 2000),
                        "event_vs_spring_non_rhoZ": perm_test(K[(K.role == "event") & (K.k.between(-1, 0))].rho_Z.values, K[K.win.isin(SPRING) & (K.k.between(-1, 0))].rho_Z.values, 2000),
                        "corr_nchar_severe_kw": float(np.corrcoef(K.nchar, K.severe)[0, 1])}
    nn = K[K.role != "event"]; cf = np.polyfit(np.log(nn.nchar), nn.rho_Z, 1); K["rhoZ_resid"] = K.rho_Z - np.polyval(cf, np.log(K.nchar)); LZc = np.polyfit(np.log(nn.nchar), nn.LZn, 1); K["LZn_resid"] = K.LZn - np.polyval(LZc, np.log(K.nchar))
    R_["afd_binary"]["rhoZ_vs_log_nchar_slope"] = float(cf[0]); R_["afd_binary"]["corr_rhoZ_lognchar"] = float(np.corrcoef(K.rho_Z, np.log(K.nchar))[0, 1])
    R_["afd_binary"]["event_vs_non_rhoZ_resid"] = perm_test(K[(K.role == "event") & (K.k.between(-1, 0))].rhoZ_resid.values, K[(K.role != "event") & (K.k.between(-1, 0))].rhoZ_resid.values, 2000)
    R_["afd_binary"]["event_vs_spring_rhoZ_resid"] = perm_test(K[(K.role == "event") & (K.k.between(-1, 0))].rhoZ_resid.values, K[K.win.isin(SPRING) & (K.k.between(-1, 0))].rhoZ_resid.values, 2000)
    R_["afd_binary"]["event_vs_non_nchar"] = perm_test(K[(K.role == "event") & (K.k.between(-1, 0))].nchar.values, K[(K.role != "event") & (K.k.between(-1, 0))].nchar.values, 2000)
    K.to_pickle(OUT + "/afd_kw.pkl")
    # AFD severe-keyword contradiction table: AFDs mentioning severe/tornado on non-event windows, and event-window D-1..D AFDs that do not
    sv = (A.kw.apply(lambda d: d["severe"] + d["tornado"] + d["supercell"])) > 0; A["sv"] = sv
    R_["afd_contradiction"] = dict(event_Dm1_D_with_severe=float(A[(A.role == "event") & A.k.between(-1, 0)].sv.mean()), nonevent_Dm1_D_with_severe=float(A[(A.role != "event") & A.k.between(-1, 0)].sv.mean()),
                                   spring_nonevent_with_severe=float(A[A.win.isin(SPRING) & A.k.between(-1, 0)].sv.mean()), event_far_k_le_m5=float(A[(A.role == "event") & (A.k <= -5)].sv.mean()),
                                   nonevent_windows_severe_share=A[A.role != "event"].groupby("win").sv.mean().round(2).to_dict())
    json.dump(R_, open(OUT + "/data_metrics.json", "w"), indent=1, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
    print("done", {k: R_["discrimination"][k]["auc"] for k in R_["discrimination"]})
if __name__ == "__main__": main()
