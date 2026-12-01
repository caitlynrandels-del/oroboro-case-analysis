"""Analysis of the ecosystem runs against the pre-registered predicates (code/prereg.json). Writes out/analysis.pkl and out/tables/*.json|csv."""
import sys, os, glob, json, pickle, collections, itertools, re
import numpy as np, pandas as pd
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as BC, ling, tank
from sklearn.metrics import roc_auc_score, roc_curve
ROOT = "/workspace/weather-eco"; RUNS = ROOT + "/out/runs"; OUT = ROOT + "/out"
DAYS = [e["id"] for e in json.load(open(ROOT + "/code/study_days.json"))]; EVENT = [d for d in DAYS if d.startswith("E")]
H = dict(cape=500.0, srh1=100.0, shr6=20.0, srh1_alt=150.0, link_km=120.0, label_km=60.0, label_min=180.0, co_thr=0.5)   # thresholds from prereg.json
def loadruns(day, mode, variant):
    out = []
    for f in sorted(glob.glob(f"{RUNS}/{day}__{mode}__{variant}__*.pkl")):
        r = pickle.load(open(f, "rb"))
        if not r.get("failed"): out.append(r)
    return out
def hav(lo1, la1, lo2, la2): return BC.hav_km(lo1, la1, lo2, la2)
def auc(y, s):
    y = np.asarray(y); s = np.asarray(s, float)
    if len(set(y)) < 2: return np.nan
    return float(roc_auc_score(y, s))
def peirce(y, s):
    y = np.asarray(y); s = np.asarray(s, float)
    if len(set(y)) < 2: return np.nan
    f, t, _ = roc_curve(y, s); return float(np.max(t - f))
def rand_idx(a, b): return tank.rand_index(a, b)
def klass(mlcape, srh1, shr6):
    if mlcape >= H["cape"] and srh1 >= H["srh1"] and shr6 >= H["shr6"]: return "H1"
    if mlcape < H["cape"] and (shr6 >= H["shr6"] or srh1 >= H["srh1_alt"]): return "H2"
    return "H3"
def raw_env_at(D, lon, lat, t0):
    """nearest FULL-GRID HRRR block (not a tank node) in the latest cycle <= t0 (else earliest)."""
    cy = [B for B in D["env"] if B["t_min"] <= t0]; B = cy[-1] if cy else D["env"][0]
    d = hav(B["lon"], B["lat"], lon, lat); k = np.unravel_index(np.nanargmin(d), d.shape)
    return {q: float(B[q][k]) for q in ("mlcape", "mlcin", "srh1", "srh3", "shr6", "shr1", "lcl_agl", "stp", "refc", "uh02", "uh25") if q in B}, float(d[k]), B["t_min"]
def label_env(D, n):
    for T in D["tor"]:
        if n["t0"] <= T["t0"] <= n["t0"] + H["label_min"] and hav(n["lon"], n["lat"], T["lon0"], T["lat0"]) <= H["label_km"]: return 1
    return 0
def main():
    A = dict(days={}, H=H); rows = []; nulls = []
    for d in DAYS:
        D = BC.load_day(d); case = BC.build_case(D); ids = case.ids; idx = {k: i for i, k in enumerate(ids)}; N0 = case.N
        env = [n for n in case.node.values() if n["dom"] == "env"]; tor = [n for n in case.node.values() if n["dom"] == "tor"]
        W = loadruns(d, "whole", "default"); B = loadruns(d, "blind", "default"); NU = loadruns(d, "null", "default")
        # ---- co-membership averages
        def lab(r, idl): m = {k: r["labels"][i] for i, k in enumerate(r["ids"]) if not r["synthetic"][i]}; return np.array([m.get(k, -1) for k in idl])
        L_whole = [lab(r, ids) for r in W]
        co = np.mean([(l[:, None] == l[None, :]).astype(float) for l in L_whole], axis=0)
        # ---- blind patch scores for env nodes
        bid = [n["id"] for n in env]
        def patch_scores(runs, nodes_by_id):
            S = []
            for r in runs:
                m = {k: r["labels"][i] for i, k in enumerate(r["ids"]) if not r["synthetic"][i]}; g = collections.defaultdict(list)
                for k in bid:
                    if k in m: g[m[k]].append(k)
                s = {}
                for lb, mem in g.items():
                    for k in mem: s[k] = (np.mean([nodes_by_id[q]["comp"] for q in mem]), np.mean([nodes_by_id[q]["stp"] for q in mem]), len(mem), mem)
                S.append(s)
            return S
        byid = {n["id"]: n for n in env}; PB = patch_scores(B, byid)
        # null runs: attributes were shuffled; rebuild exactly
        PN = []
        for r in NU:
            cc = BC.build_case(D, r["case_cfg"], seed=0); bn = {n["id"]: n for n in cc.node.values() if n["dom"] == "env"}; PN += patch_scores([r], bn)
        for n in env:
            y = label_env(D, n); b2 = BC.outlook_cat_at(D, n["lon"], n["lat"], 0)
            sb = np.mean([p[n["id"]][0] for p in PB]) if PB else np.nan; sbs = np.mean([p[n["id"]][1] for p in PB]) if PB else np.nan
            sn = np.mean([p[n["id"]][0] for p in PN]) if PN else np.nan
            rows.append(dict(day=d, id=n["id"], cyc=n["cyc"], lon=n["lon"], lat=n["lat"], y=y, B1_stp=n["stp"], B2_outlook=b2, B3_comp=n["comp"], S_patch=sb, S_patch_stp=sbs, S_null=sn,
                             mlcape=n["mlcape"], srh1=n["srh1"], shr6=n["shr6"], lcl=n["lcl_agl"], mlcin=n["mlcin"], uh=n["uh25"], klass=klass(n["mlcape"], n["srh1"], n["shr6"])))
        # ---- tornado clusters: classes, co-membership, patches
        tc = []
        for j in tor:
            raw, dist, tcyc = raw_env_at(D, j["lon"], j["lat"], j["t0"]); kr = klass(raw["mlcape"], raw["srh1"], raw["shr6"])
            ji = idx[j["id"]]; mem = [n for n in env if co[idx[n["id"]], ji] >= H["co_thr"]]; kp = None
            if mem: kp = klass(np.mean([n["mlcape"] for n in mem]), np.mean([n["srh1"] for n in mem]), np.mean([n["shr6"] for n in mem]))
            sig = {c: any(klass(n["mlcape"], n["srh1"], n["shr6"]) == c for n in mem) for c in ("H1", "H2", "H3")} if mem else {c: False for c in ("H1", "H2", "H3")}
            tc.append(dict(id=j["id"], lon=j["lon"], lat=j["lat"], t0=j["t0"], t1=j["t1"], n_rec=j["n_rec"], ef=j["efmax"], corr=j["corr"], raw=raw, raw_dist_km=dist, klass_raw=kr, klass_patch=kp, n_env_members=len(mem), carries_class=sig[kr],
                           outlook_dn=[BC.outlook_cat_at(D, j["lon"], j["lat"], k) for k in range(len(D["outlook"]))], tracks=j["tracks"]))
        # ---- stability and cross-run Rand
        pw = [rand_idx(a, b) for a, b in itertools.combinations(L_whole, 2)] if len(L_whole) > 1 else []
        envidx = [idx[n["id"]] for n in env]; p1 = []
        for r_w, r_b in zip(W, B):
            lb = lab(r_b, [k for k in bid]); lw = lab(r_w, ids)[envidx]; p1.append(rand_idx(lw, lb))
        # ---- outlook drift
        od = []
        for k, o in enumerate(D["outlook"]):
            od.append(dict(k=k, hhmm=o["hhmm"], cats={c["label"]: (c["lon"], c["lat"], c["area"]) for c in o["cats"]}))
        # ---- contradictions (whole default seeds)
        elock = collections.defaultdict(list)
        for r in W:
            for kk, v in r["edge_lock"].items(): elock[kk].append(v)
        contra = [dict(edge=k, lock=float(np.mean(v)), note=next((e["note"] for e in case.edges if f'{e["a"]}|{e["b"]}|{e["type"]}' == k), "")) for k, v in elock.items() if k.endswith("|contradict")]
        # ---- text, MIDI
        mcd = []
        for n in case.node.values():
            if n["dom"] != "mcd": continue
            t = n["text"]; s = ling.stats(t); ji = idx[n["id"]]; ct = float(np.mean([co[ji, idx[j["id"]]] for j in tor])) if tor else 0.0
            mcd.append(dict(id=n["id"], num=n["num"], bits=s["bits"], rho_Z=s["rho_Z"], rho_R=s["rho_R"], LZn=s["LZn"], mentions_tornado=bool(re.search(r"tornado", t, re.I)), co_tor=ct, lon=n["lon"], lat=n["lat"], text=t[:300]))
        sw = open(f"{ROOT}/data/raw/spc_text/{d.replace('-', '')}_SWODY1.txt".replace(d, D["meta"]["day"].replace("-", ""))).read(); s = ling.stats(sw[:20000])
        s_mean = np.mean([r["s_mean"][:N0] for r in W], axis=0); pos = np.mean([r["pos_mean"][:N0] for r in W], axis=0)
        # ---- variants
        var = {}
        for f in sorted(set(os.path.basename(x).split("__")[2] for x in glob.glob(f"{RUNS}/{d}__whole__*.pkl"))):
            rr = loadruns(d, "whole", f); lv = [lab(r, ids) for r in rr]
            cov = [np.mean([any(l[idx[n["id"]]] == l[idx[j["id"]]] for n in env) for j in tor]) if tor else np.nan for l in lv]
            var[f] = dict(n=len(rr), clusters=float(np.mean([len(set(l)) for l in lv])), rand_vs_default=float(np.mean([rand_idx(a, b) for a in lv for b in L_whole[:3]])), steady=float(np.mean([r["steady"] for r in rr])),
                          popups=float(np.mean([len(r["pop_log"]) for r in rr])), tor_cov=float(np.nanmean(cov)) if tor else np.nan, ticks=float(np.mean([r["ticks"] for r in rr])), wall=float(np.mean([r["wall_s"] for r in rr])))
        pops = [dict(day=d, **p, variant=r["variant"]) for r in W for p in r["pop_log"]]
        A["days"][d] = dict(meta=D["meta"], N0=N0, n_by_dom=case.info["n_by_dom"], n_edges=case.info["n_edges"], co=co.astype("f4"), ids=ids, tor=tc, stab=pw, p1=p1, outlook=od, contra=contra, mcd=mcd,
                            swody1=dict(bits=s["bits"], rho_Z=s["rho_Z"], rho_R=s["rho_R"], LZn=s["LZn"]), s_mean=s_mean, pos=pos, var=var, pops=pops, labels=L_whole[0], steady=[r["steady_tick"] for r in W], sponge=W[0]["sponge"], levy=[r["levy_total"] for r in W],
                            transcriber=W[0]["transcriber"], tors_total=len(D["tor"]), warn_total=len(D["warn_to"]), lsr_total={k: sum(1 for x in D["lsr"] if x["kind"] == k) for k in ("tor", "hail", "wind")})
        print(d, "ok", flush=True)
    df = pd.DataFrame(rows); A["env"] = df; df.to_csv(OUT + "/env_nodes.csv", index=False)
    pickle.dump(A, open(OUT + "/analysis.pkl", "wb")); print("saved")
if __name__ == "__main__": main()
