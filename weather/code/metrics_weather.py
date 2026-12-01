"""Pooled metrics, bootstrap, hypothesis-class coding, predicate evaluation. Reads out/analysis.pkl; writes out/metrics.json."""
import sys, os, json, pickle, collections
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_weather import auc, peirce, DAYS, EVENT, H, OUT
A = pickle.load(open(OUT + "/analysis.pkl", "rb")); df = A["env"]; M = {}
SC = ["B1_stp", "B2_outlook", "B3_comp", "S_patch", "S_null"]
def pooled(sub, rng, nb=1000):
    out = {}
    days = sorted(sub.day.unique())
    for s in SC:
        ok = sub[s].notna(); a = auc(sub.y[ok], sub[s][ok]); p = peirce(sub.y[ok], sub[s][ok]); bs = []
        for _ in range(nb):
            pick = rng.choice(days, size=len(days)); b = pd.concat([sub[sub.day == q] for q in pick]); okb = b[s].notna(); v = auc(b.y[okb], b[s][okb])
            if np.isfinite(v): bs.append(v)
        out[s] = dict(auc=a, peirce=p, lo=float(np.percentile(bs, 5)) if bs else None, hi=float(np.percentile(bs, 95)) if bs else None)
    return out
rng = np.random.default_rng(7)
M["pooled_all"] = pooled(df, rng); M["pooled_event"] = pooled(df[df.day.isin(EVENT)], rng)
M["per_day_auc"] = {d: {s: auc(df[df.day == d].y, df[df.day == d][s].fillna(0)) for s in SC} for d in DAYS}
M["base_rate"] = {d: float(df[df.day == d].y.mean()) for d in DAYS}
M["n_env"] = {d: int((df.day == d).sum()) for d in DAYS}
# paired difference S_patch - B1 (event pooled), bootstrap over days
ev = df[df.day.isin(EVENT)]; diffs = []
for _ in range(1000):
    pk = rng.choice(EVENT, size=len(EVENT)); b = pd.concat([ev[ev.day == q] for q in pk]); diffs.append(auc(b.y, b.S_patch.fillna(0)) - auc(b.y, b.B1_stp))
M["diff_patch_minus_stp_event"] = dict(mean=float(np.nanmean(diffs)), lo=float(np.nanpercentile(diffs, 5)), hi=float(np.nanpercentile(diffs, 95)))
diffs = []
for _ in range(1000):
    pk = rng.choice(EVENT, size=len(EVENT)); b = pd.concat([ev[ev.day == q] for q in pk]); diffs.append(auc(b.y, b.B3_comp) - auc(b.y, b.B1_stp))
M["diff_comp_minus_stp_event"] = dict(mean=float(np.nanmean(diffs)), lo=float(np.nanpercentile(diffs, 5)), hi=float(np.nanpercentile(diffs, 95)))
# env-node class table
M["env_class_rate"] = {k: dict(n=int((df.klass == k).sum()), y_rate=float(df[df.klass == k].y.mean()) if (df.klass == k).any() else None) for k in ("H1", "H2", "H3")}
M["stp_ge1"] = dict(n=int((df.B1_stp >= 1).sum()), y_rate=float(df[df.B1_stp >= 1].y.mean()), n_event=int(((df.B1_stp >= 1) & df.day.isin(EVENT)).sum()), n_control=int(((df.B1_stp >= 1) & ~df.day.isin(EVENT)).sum()))
M["stp_lt1_y"] = float(df[df.B1_stp < 1].y.mean())
# tornado clusters: classes, SAXO
tc_rows = []
for d in DAYS:
    for t in A["days"][d]["tor"]: tc_rows.append(dict(day=d, **{k: t[k] for k in ("id", "lon", "lat", "t0", "n_rec", "ef", "corr", "klass_raw", "klass_patch", "n_env_members", "carries_class", "raw_dist_km")}, mlcape=t["raw"]["mlcape"], srh1=t["raw"]["srh1"], shr6=t["raw"]["shr6"], stp=t["raw"]["stp"], lcl=t["raw"]["lcl_agl"], mlcin=t["raw"]["mlcin"], uh=t["raw"].get("uh25", np.nan), dn13=t["outlook_dn"][0], dn20=t["outlook_dn"][2]))
tc = pd.DataFrame(tc_rows); tc.to_csv(OUT + "/tornado_clusters.csv", index=False); M["n_tor_clusters"] = int(len(tc))
M["class_counts"] = {k: int((tc.klass_raw == k).sum()) for k in ("H1", "H2", "H3")}
M["class_by_ef"] = {k: {ef: int(((tc.klass_raw == k) & (tc.ef == ef)).sum()) for ef in sorted(tc.ef.unique())} for k in ("H1", "H2", "H3")}
M["tor_stp_ge1_frac"] = float((tc.stp >= 1).mean()); M["tor_stp_ge03_frac"] = float((tc.stp >= 0.3).mean()); M["tor_stp_lt03_frac"] = float((tc.stp < 0.3).mean())
M["tor_weighted_h"] = {k: int(tc[tc.klass_raw == k].n_rec.sum()) for k in ("H1", "H2", "H3")}
def saxo(sub):
    n = len(sub)
    if n == 0: return "O", 0, None
    f = float(sub.carries_class.mean())
    if n >= 3 and f >= 0.5: return "S", n, f
    if n >= 3 and f < 0.25: return "X", n, f
    return "A", n, f
M["saxo"] = {d: {k: dict(zip(("code", "n", "frac_in_signature_patch"), saxo(tc[(tc.day == d) & (tc.klass_raw == k)]))) for k in ("H1", "H2", "H3")} for d in DAYS}
M["saxo_pooled"] = {k: dict(zip(("code", "n", "frac_in_signature_patch"), saxo(tc[(tc.klass_raw == k) & tc.day.isin(EVENT)]))) for k in ("H1", "H2", "H3")}
# post-hoc conditional coding (NOT pre-registered): only clusters whose whole-run patch contains >=1 sampled env node
def saxo_cond(sub):
    e = sub[sub.n_env_members > 0]; n = len(e)
    if n == 0: return "O", 0, None
    f = float(e.carries_class.mean())
    if n >= 3 and f >= 0.5: return "S", n, f
    if n >= 3 and f < 0.25: return "X", n, f
    return "A", n, f
M["saxo_conditional_posthoc"] = {k: dict(zip(("code", "n_with_env", "frac"), saxo_cond(tc[(tc.klass_raw == k) & tc.day.isin(EVENT)]))) for k in ("H1", "H2", "H3")}
M["saxo_cond_by_day"] = {d: {k: dict(zip(("code", "n_with_env", "frac"), saxo_cond(tc[(tc.day == d) & (tc.klass_raw == k)]))) for k in ("H1", "H2", "H3")} for d in DAYS}
M["tor_env_coverage"] = {d: float((tc[tc.day == d].n_env_members > 0).mean()) if (tc.day == d).any() else None for d in DAYS}
# predicates
P = {}
P["P1"] = {d: float(np.mean(A["days"][d]["p1"])) for d in DAYS}; P["P1_pass_days"] = int(sum(v >= 0.80 for v in P["P1"].values()))
node_auc = M["pooled_all"]["B3_comp"]["auc"]; patch_auc = M["pooled_all"]["S_patch"]["auc"]; P["P2"] = dict(node=node_auc, patch=patch_auc, diff=abs(patch_auc - node_auc), pass_=bool(abs(patch_auc - node_auc) <= 0.05))
ok = tc[tc.klass_patch.notna()]; P["P3"] = dict(agree=float((ok.klass_raw == ok.klass_patch).mean()), n=int(len(ok)), n_all=int(len(tc)), pass_=bool((ok.klass_raw == ok.klass_patch).mean() >= 0.8))
P["P4"] = {d: float(np.mean(A["days"][d]["stab"])) if A["days"][d]["stab"] else None for d in DAYS}; P["P4_pass_days"] = int(sum(v is not None and v >= 0.9 for v in P["P4"].values()))
M["predicates"] = P
# variants: robustness table pooled over days
V = collections.defaultdict(list)
for d in DAYS:
    for k, v in A["days"][d]["var"].items(): V[k].append(v)
M["variants"] = {k: dict(n_days=len(v), clusters=float(np.mean([x["clusters"] for x in v])), rand_vs_default=float(np.mean([x["rand_vs_default"] for x in v])), steady=float(np.mean([x["steady"] for x in v])), popups=float(np.mean([x["popups"] for x in v])),
                         tor_cov=float(np.nanmean([x["tor_cov"] for x in v if x["tor_cov"] == x["tor_cov"]])), wall=float(np.mean([x["wall"] for x in v]))) for k, v in V.items()}
# co-location pattern: tornado clusters co-clustered with >=1 env node; enrichment of env comp among co-members vs day mean
enr = []
for d in EVENT:
    D = A["days"][d]; ids = D["ids"]; idx = {k: i for i, k in enumerate(ids)}; co = D["co"]; e = df[df.day == d]; envids = list(e.id)
    for t in D["tor"]:
        j = idx[t["id"]]; mem = [k for k in envids if co[idx[k], j] >= H["co_thr"]]
        if mem: enr.append(dict(day=d, tor=t["id"], n=len(mem), comp_mem=float(e[e.id.isin(mem)].B3_comp.mean()), comp_day=float(e.B3_comp.mean()), stp_mem=float(e[e.id.isin(mem)].B1_stp.mean()), stp_day=float(e.B1_stp.mean())))
en = pd.DataFrame(enr); M["coloc"] = dict(n_clusters_with_env=int(len(en)), n_clusters=int(sum(len(A["days"][d]["tor"]) for d in EVENT)), comp_mem=float(en.comp_mem.mean()), comp_day=float(en.comp_day.mean()),
    stp_mem=float(en.stp_mem.mean()), stp_day=float(en.stp_day.mean()), frac_comp_above_day=float((en.comp_mem > en.comp_day).mean()))
# residuals
M["resid"] = dict(stp_ge1_no_tor=int(((df.B1_stp >= 1) & (df.y == 0)).sum()), stp_ge1=int((df.B1_stp >= 1).sum()), tor_without_env=int((tc.n_env_members == 0).sum()), tor_total=int(len(tc)),
                  contradictions={d: [c for c in A["days"][d]["contra"] if "SYN." not in c["edge"]] for d in DAYS}, synthetic_contradict_edges={d: sum(1 for c in A["days"][d]["contra"] if "SYN." in c["edge"]) for d in DAYS})
# outlook
od = []
for d in EVENT:
    sub = tc[tc.day == d]; od.append(dict(day=d, n=len(sub), **{f"in_ENHplus_{k}": float((np.array([t["outlook_dn"][k] for t in A["days"][d]["tor"]]) >= 5).mean()) for k in range(4)}, **{f"in_SLGTplus_{k}": float((np.array([t["outlook_dn"][k] for t in A["days"][d]["tor"]]) >= 4).mean()) for k in range(4)}))
M["outlook_cov"] = od
# text
mc = pd.DataFrame([dict(day=d, **{k: v for k, v in m.items() if k != "text"}) for d in DAYS for m in A["days"][d]["mcd"]])
M["mcd"] = dict(n=int(len(mc)), rhoZ_tor_mention=float(mc[mc.mentions_tornado].rho_Z.mean()), rhoZ_other=float(mc[~mc.mentions_tornado].rho_Z.mean()), n_mention=int(mc.mentions_tornado.sum()),
                co_tor_mention=float(mc[mc.mentions_tornado].co_tor.mean()), co_tor_other=float(mc[~mc.mentions_tornado].co_tor.mean()), corr_rhoZ_cotor=float(np.corrcoef(mc.rho_Z, mc.co_tor)[0, 1]) if mc.co_tor.std() > 0 else None)
mc.to_csv(OUT + "/mcd_text.csv", index=False)
M["popups"] = collections.Counter(p["type"] for d in DAYS for p in A["days"][d]["pops"]); M["popups"] = dict(M["popups"])
M["stab_all"] = float(np.mean([v for v in P["P4"].values() if v])); M["steady_frac"] = float(np.mean([np.mean([s is not None for s in A["days"][d]["steady"]]) for d in DAYS]))
json.dump(M, open(OUT + "/metrics.json", "w"), indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
print(json.dumps({k: M[k] for k in ("pooled_all", "pooled_event", "diff_patch_minus_stp_event", "diff_comp_minus_stp_event", "class_counts", "saxo_pooled", "predicates", "coloc", "resid")}, indent=1, default=str)[:6000])
