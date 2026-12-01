"""Part 2 of the v2 analysis: tank-based results (patches, predicates V1-V4, next-day patch predictor, season structure, contradictions, pop-ups, severe-everyday integration).
Reads out/v2/runs/*.pkl and part-1 outputs; writes out/v2/tank_metrics.json."""
import sys, os, json, glob, pickle, itertools, collections
import numpy as np, pandas as pd
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as BC, tank
R = "/workspace/weather-eco"; OUT = R + "/out/v2"; M = json.load(open(R + "/code/wx_manifest.json")); WIN = {w["id"]: w for w in M["windows"]}
EVENTS = ["E1", "E2", "E3", "E4", "E5", "E6"]; STUDY = EVENTS + ["C1", "C2"]; rng = np.random.default_rng(20261130)
RI = tank.rand_index
def load_runs():
    D = collections.defaultdict(list)
    for f in sorted(glob.glob(OUT + "/runs/*.pkl")):
        r = pickle.load(open(f, "rb"))
        if r.get("failed"): D["FAILED"].append(f); continue
        r["seed"] = r["cfg"]["seed"]; D[(r["win"], r["mode"], r["variant"])].append(r)
    return D
def lab(r, ids):
    m = {k: r["labels"][i] for i, k in enumerate(r["ids"]) if not r["synthetic"][i]}; return np.array([m.get(k, -999) for k in ids])
def eta_adj(v, g):
    v = np.asarray(v, float); g = np.asarray(g); ok = np.isfinite(v); v = v[ok]; g = g[ok]; n = len(v); u = np.unique(g); K = len(u)
    if K < 2 or K >= n: return np.nan
    gm = {k: v[g == k].mean() for k in u}; ssb = sum((g == k).sum() * (gm[k] - v.mean()) ** 2 for k in u); sst = ((v - v.mean()) ** 2).sum(); ssw = sst - ssb; msw = ssw / (n - K)
    return float((ssb - (K - 1) * msw) / (sst + msw))
def kmeans_labels(nodes, K, seed=0):
    from sklearn.cluster import KMeans
    X = np.array([[*BC.km_xy(n["lon"], n["lat"], -95, 37) / 1000.0 / 400.0, n["k"]] for n in nodes]); return KMeans(K, n_init=3, random_state=seed).fit_predict(X)
def main():
    D = load_runs(); out = {"failed": len(D.pop("FAILED", []))}; nruns = sum(len(v) for v in D.values()); out["n_runs"] = nruns
    out["n_runs_by_mode"] = {m: sum(len(v) for k, v in D.items() if k[1] == m) for m in ("everyday", "null", "mixed")}
    ST = pd.read_pickle(OUT + "/station_days.pkl"); ST["id"] = [f"S.{s}.{k:+d}" for s, k in zip(ST.st, ST.k)]
    ST = ST.set_index(["win", "id"]); P = pickle.load(open(OUT + "/wx_E1.pkl", "rb"))
    V1 = {}; V2 = {}; V3 = {}; V4 = {}; V4b = {}; seasonrows = []; ndrows = []; contra = []; split = []; pops = collections.Counter(); popex = {}; popeff = {}
    ND = pd.read_pickle(OUT + "/nextday_base.pkl"); ND["tank"] = np.nan; ND["tank_null"] = np.nan; ND["tank_mixed"] = np.nan
    ID = {}
    for w in WIN:
        runs = D.get((w, "everyday", "default"), [])
        if not runs: continue
        ids = [i for i in runs[0]["ids"] if not runs[0]["synthetic"][runs[0]["ids"].index(i)]]; L = np.array([lab(r, ids) for r in runs]); stn = [i for i, k in enumerate(ids) if k.startswith("S.")]; afd = [i for i, k in enumerate(ids) if k.startswith("A.")]
        V1[w] = float(np.mean([RI(L[a], L[b]) for a, b in itertools.combinations(range(len(L)), 2)])); ID[w] = ids
        nodes_st = [dict(lon=runs[0]["anchor"][i][0], lat=runs[0]["anchor"][i][1]) for i in stn]
        # node attributes
        info = {}
        for r in ST.loc[w].itertuples(): info[r.Index] = r
        kk = np.array([int(ids[i].split(".")[-1]) for i in stn]); zz = np.array([info[ids[i]].tmax_z for i in stn]); lons = np.array([info[ids[i]].lon for i in stn]); lats = np.array([info[ids[i]].lat for i in stn])
        # V3: eta2 on patches: real, null, kmeans(same K), size-matched random permutation
        reals = []; kms = []; perms = []; nulls = []
        for r in L:
            g = r[stn]; reals.append(eta_adj(zz, g)); K = len(np.unique(g)); node = [dict(lon=lons[j], lat=lats[j], k=kk[j]) for j in range(len(stn))]
            kms.append(eta_adj(zz, kmeans_labels(node, K))); perms.append(eta_adj(zz, rng.permutation(g)))
        for r in D.get((w, "null", "default", ), []): nulls.append(eta_adj(zz, lab(r, ids)[stn]))
        V3[w] = dict(real=float(np.nanmean(reals)), kmeans=float(np.nanmean(kms)), perm=float(np.nanmean(perms)), null=float(np.nanmean(nulls)) if nulls else np.nan, null_max=float(np.nanmax(nulls)) if nulls else np.nan, K=float(np.mean([len(np.unique(r[stn])) for r in L])), n_stn=len(stn))
        # V4: AFD co-membership
        if afd:
            aw = np.array([ids[i].split(".")[1] for i in afd]); ak = np.array([int(ids[i].split(".")[-1]) for i in afd]); same_w = []; diff_w = []; same_w2 = []; diff_same_day = []
            for r in L:
                g = r[afd]
                for a, b in itertools.combinations(range(len(afd)), 2):
                    s = g[a] == g[b]
                    if aw[a] == aw[b]:
                        (same_w if abs(ak[a] - ak[b]) == 1 else same_w2 if abs(ak[a] - ak[b]) >= 2 else []).append(s)
                    elif ak[a] == ak[b]: diff_same_day.append(s)
                    else: diff_w.append(s)
            V4[w] = dict(same_wfo_adjacent_days=float(np.mean(same_w)) if same_w else np.nan, same_wfo_ge2days=float(np.mean(same_w2)) if same_w2 else np.nan, diff_wfo_same_day=float(np.mean(diff_same_day)) if diff_same_day else np.nan, diff_wfo_diff_day=float(np.mean(diff_w)) if diff_w else np.nan)
        # patch statistics for seasonal analysis
        cl = []; ext = []; xday = []
        for r in L:
            g = r[stn]; cnt = collections.Counter(g); cl.append(len(cnt)); ext.append(np.mean([cnt[x] for x in g]))
            xday.append(np.mean([len(set(kk[g == x])) > 1 for x in np.unique(g) if (g == x).sum() > 1]) if (collections.Counter(g).most_common(1)[0][1] > 1) else 0.0)
        seasonrows.append(dict(win=w, month=int(WIN[w]["centre"][5:7]), role=WIN[w]["role"], n_patches=float(np.mean(cl)), n_stn=len(stn), mean_patch_size_per_node=float(np.mean(ext)), frac_multi_day_patches=float(np.mean(xday))))
        # next-day predictors from patches
        for tag, rr in (("tank", runs), ("tank_null", D.get((w, "null", "default"), [])), ("tank_mixed", D.get((w, "mixed", "default"), []))):
            if not rr: continue
            acc = collections.defaultdict(list)
            for r in rr:
                idr = [i for i in r["ids"]]; lb = {k: r["labels"][i] for i, k in enumerate(idr) if not r["synthetic"][i]}
                by = collections.defaultdict(list)
                for k, g in lb.items():
                    if k.startswith("S.") and (w, k) in ST.index and np.isfinite(ST.loc[(w, k)].tmax_anom if not isinstance(ST.loc[(w, k)], pd.DataFrame) else np.nan): by[g].append(k)
                for g, mem in by.items():
                    for k in mem:
                        s_, kk_ = k.split(".")[1], int(k.split(".")[2])
                        # patch mean over members on the SAME day as the target station-day (uses only day-d information)
                        same = [ST.loc[(w, m)].tmax_anom for m in mem if int(m.split(".")[2]) == kk_]
                        acc[(s_, kk_)].append(float(np.mean(same)))
            for (s_, kk_), v in acc.items():
                i = ND.index[(ND.win == w) & (ND.st == s_) & (ND.k == kk_)]
                if len(i): ND.loc[i, tag] = float(np.mean(v))
        # contradiction edges, same-day close pairs in different patches
        for r in runs:
            for key, v in r["edge_lock"].items():
                if key.endswith("contradict"): contra.append(dict(win=w, key=key, lock=v))
        close = [(a, b) for a, b in itertools.combinations(range(len(stn)), 2) if kk[a] == kk[b] and BC.hav_km(lons[a], lats[a], lons[b], lats[b]) <= 150]
        for a, b in close:
            same = np.mean([L[s][stn[a]] == L[s][stn[b]] for s in range(len(L))]); split.append(dict(win=w, a=ids[stn[a]], b=ids[stn[b]], same_patch=float(same), dz=float(abs(zz[a] - zz[b])) if np.isfinite(zz[a]) and np.isfinite(zz[b]) else np.nan))
    # V2: mixed vs everyday
    for w in STUDY:
        me = D.get((w, "mixed", "default"), []); ev = D.get((w, "everyday", "default"), [])
        if not me or not ev: continue
        ids = [i for i in ev[0]["ids"] if i.startswith(("S.", "A."))]
        Lm = np.array([lab(r, ids) for r in me]); Le = np.array([lab(r, ids) for r in ev])
        cross = np.mean([RI(a, b) for a in Lm for b in Le]); wm = np.mean([RI(a, b) for a, b in itertools.combinations(Lm, 2)]); we = np.mean([RI(a, b) for a, b in itertools.combinations(Le, 2)])
        V2[w] = dict(mixed_vs_everyday=float(cross), within_mixed=float(wm), within_everyday=float(we), n_nodes_mixed=int(me[0]["N0"]), n_nodes_everyday=int(ev[0]["N0"]))
        sv = D.get((w, "mixed", "sevscale"), [])
        if sv: V2[w]["sevscale_vs_everyday"] = float(np.mean([RI(lab(r, ids), b) for r in sv for b in Le]))
    # severe-everyday integration in mixed runs
    integ = []
    c_aff = json.load(open(OUT + "/data_metrics.json"))["affected_list"]
    for w in EVENTS:
        me = D.get((w, "mixed", "default"), [])
        for r in me:
            lb = {k: r["labels"][i] for i, k in enumerate(r["ids"]) if not r["synthetic"][i]}; tors = [k for k in lb if k.startswith("T.")]; sts = [k for k in lb if k.startswith("S.")]
            for t in tors:
                mem = [s for s in sts if lb[s] == lb[t]]; env = [k for k in lb if k.startswith("E.") and lb[k] == lb[t]]
                integ.append(dict(win=w, seed=r["seed"], tor=t, n_stn=len(mem), n_env=len(env), k0=sum(1 for s in mem if s.endswith(".+0")), affected=sum(1 for s in mem if s.split(".")[1] in c_aff[w])))
    I = pd.DataFrame(integ)
    out["integration"] = dict(n=int(len(I)), frac_tor_with_station=float((I.n_stn > 0).mean()) if len(I) else None, frac_tor_with_env=float((I.n_env > 0).mean()) if len(I) else None, mean_stn_per_tor=float(I.n_stn.mean()) if len(I) else None, frac_stn_on_D=float(I.k0.sum() / max(1, I.n_stn.sum())) if len(I) else None, frac_stn_affected=float(I.affected.sum() / max(1, I.n_stn.sum())) if len(I) else None, by_win=I.groupby("win")[["n_stn", "n_env", "k0"]].mean().round(2).to_dict("index") if len(I) else {})
    # pop-ups (all runs)
    for k, rr in D.items():
        for r in rr:
            for p in r["pop_log"]:
                pops[(r["mode"], r["variant"], p["type"])] += 1; popex.setdefault(p["type"], {kk: p[kk] for kk in p if kk in ("type", "text", "effect", "note", "ncd", "nearest_text_node", "synthetic", "kind", "links")})
    out["popups"] = dict(counts={f"{a}|{b}|{c}": v for (a, b, c), v in sorted(pops.items())}, examples=popex)
    # pop-up effect on partitions: default vs nopopups vs popups_heavy, seed matched, vs seed-to-seed baseline
    eff = []
    for w in WIN:
        de = {r["seed"]: r for r in D.get((w, "everyday", "default"), [])}; ids = ID.get(w)
        if not ids: continue
        for v in ("nopopups", "popups_heavy"):
            for r in D.get((w, "everyday", v), []):
                if r["seed"] in de: eff.append(dict(win=w, v=v, ri=RI(lab(r, ids), lab(de[r["seed"]], ids)), n_pop=len(r["pop_log"]), n_pop_def=len(de[r["seed"]]["pop_log"])))
        seeds = sorted(de); base = [RI(lab(de[a], ids), lab(de[b], ids)) for a, b in itertools.combinations(seeds, 2)]
        eff.append(dict(win=w, v="default_seed_pairs", ri=float(np.mean(base)), n_pop=np.nan, n_pop_def=np.mean([len(r["pop_log"]) for r in de.values()])))
    E = pd.DataFrame(eff); out["popup_effect"] = E.groupby("v")[["ri", "n_pop", "n_pop_def"]].mean().round(3).to_dict("index")
    # variant sensitivity: mean cluster count and Rand vs default (seed-matched)
    var = {}
    for v in ("rs0.5", "rs2", "tau0.5", "tau2", "prox0.4", "prox0.6", "noling", "nopopups", "popups_heavy"):
        ri = []; nc = []
        for w in WIN:
            de = {r["seed"]: r for r in D.get((w, "everyday", "default"), [])}; ids = ID.get(w)
            for r in D.get((w, "everyday", v), []):
                if r["seed"] in de and ids: ri.append(RI(lab(r, ids), lab(de[r["seed"]], ids))); nc.append(len(set(lab(r, ids))))
        var[v] = dict(rand_vs_default=float(np.mean(ri)), mean_clusters=float(np.mean(nc)), n=len(ri))
    var["default"] = dict(mean_clusters=float(np.mean([len(set(lab(r, ID[w]))) for w in WIN if w in ID for r in D[(w, "everyday", "default")]])))
    out["variants"] = var
    out["V1"] = dict(by_win=V1, mean=float(np.mean(list(V1.values()))), min=float(np.min(list(V1.values()))), threshold=0.90)
    out["V2"] = dict(by_win=V2, mean_cross=float(np.mean([v["mixed_vs_everyday"] for v in V2.values()])), mean_within_mixed=float(np.mean([v["within_mixed"] for v in V2.values()])), mean_within_everyday=float(np.mean([v["within_everyday"] for v in V2.values()])), threshold=0.80)
    d3 = pd.DataFrame(V3).T; out["V3"] = dict(by_win=V3, mean_real=float(d3.real.mean()), mean_kmeans=float(d3.kmeans.mean()), mean_perm=float(d3.perm.mean()), mean_null=float(d3.null.mean()), frac_real_gt_null_max=float((d3.real > d3.null_max).mean()), frac_real_gt_kmeans=float((d3.real > d3.kmeans).mean()))
    d4 = pd.DataFrame(V4).T; out["V4"] = dict(by_win=V4, mean=d4.mean().round(3).to_dict())
    SR = pd.DataFrame(seasonrows); SR.to_pickle(OUT + "/season_tank.pkl"); out["season_tank"] = SR.set_index("win").round(3).to_dict("index")
    out["season_tank_corr"] = dict(n_patches_vs_cos_month=float(np.corrcoef(SR.n_patches, np.cos(2 * np.pi * (SR.month - 1) / 12))[0, 1]), n_patches_vs_sin_month=float(np.corrcoef(SR.n_patches, np.sin(2 * np.pi * (SR.month - 1) / 12))[0, 1]))
    # next-day skill incl. tank
    def skill(df, col):
        d = df.dropna(subset=[col]); return float(1 - ((d[col] - d.y) ** 2).mean() / (d.clim - d.y).pow(2).mean()) if len(d) else np.nan
    ND.to_pickle(OUT + "/nextday_all.pkl"); ND = ND.dropna(subset=["tank", "tank_null"]).copy(); res = {"n_common_rows": int(len(ND))}; wl = [w for w in WIN if (ND.win == w).any()]  # all predictors scored on the same rows
    for c in ("pers", "nbr", "tank", "tank_null"):
        res[c] = dict(skill=skill(ND, c), n=int(ND[c].notna().sum()))
    sub = ND[ND.win.isin(STUDY)].dropna(subset=["tank_mixed"]); res["study_windows"] = {c: dict(skill=skill(sub, c), n=int(len(sub))) for c in ("pers", "nbr", "tank", "tank_mixed", "tank_null")}
    bs = {c: [] for c in ("pers", "nbr", "tank", "tank_null")}; bd = []
    for _ in range(1000):
        pick = rng.choice(wl, len(wl)); df = pd.concat([ND[ND.win == w] for w in pick])
        for c in bs: bs[c].append(skill(df, c))
        bd.append(skill(df, "tank") - skill(df, "nbr"))
    for c in bs: res[c]["ci90"] = [float(np.nanpercentile(bs[c], 5)), float(np.nanpercentile(bs[c], 95))]
    res["tank_minus_nbr_ci90"] = [float(np.nanpercentile(bd, 5)), float(np.nanpercentile(bd, 95))]; res["tank_minus_nbr"] = res["tank"]["skill"] - res["nbr"]["skill"]
    out["nextday"] = res
    cs = pd.DataFrame(contra); out["contradict_edges"] = dict(n=int(len(cs)), mean_lock=float(cs.lock.mean()) if len(cs) else None, by_win_mean=cs.groupby("win").lock.mean().round(2).to_dict() if len(cs) else {})
    sp = pd.DataFrame(split); out["close_pairs"] = dict(n=int(len(sp)), mean_same_patch=float(sp.same_patch.mean()), frac_never_together=float((sp.same_patch == 0).mean()), similar_z_split=float((sp[sp.dz < 0.5].same_patch == 0).mean()) if (sp.dz < 0.5).any() else None, n_similar=int((sp.dz < 0.5).sum()), dissimilar_together=float((sp[sp.dz >= 1.5].same_patch > 0.5).mean()) if (sp.dz >= 1.5).any() else None, n_dissimilar=int((sp.dz >= 1.5).sum()))
    sp.to_pickle(OUT + "/close_pairs.pkl")
    json.dump(out, open(OUT + "/tank_metrics.json", "w"), indent=1, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
    print("n_runs", nruns, "V1", out["V1"]["mean"], "V2", out["V2"]["mean_cross"], "V3", out["V3"]["mean_real"], out["V3"]["mean_null"], out["V3"]["mean_kmeans"], "nextday", {k: res[k]["skill"] for k in ("pers", "nbr", "tank", "tank_null")})
if __name__ == "__main__": main()
