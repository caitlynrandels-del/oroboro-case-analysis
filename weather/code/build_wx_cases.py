"""Everyday-weather Cases for the ecosystem tank (layer everyday-v2). Declared rules: code/prereg_v2.json. Every number below is a parameter (WX_CFG).
mode 'everyday': station-day + AFD nodes of one 9-day window only.  mode 'mixed': the existing severe Case of the event window (build_cases.build_case, unchanged)
extended with the same everyday nodes, time-shifted onto the severe case clock (minutes since 12Z of day D)."""
import sys, os, pickle, json, copy
import numpy as np, pandas as pd
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as BC
R = "/workspace/weather-eco"
WX_CFG = dict(rs=400000.0, tau=1440.0, zs=10.0, st_link_km=200.0, chg_c=10.0, nov_mode="abs_z", use_afd=True, regions=None, shuffle_nov=False, shuffle_seed=0, max_afd_chars=2500,
              W_LEVY=dict(clear=1, detach=7, fail=2, colonize=14, exit=4, extract=4))
def load_wx(win): return pickle.load(open(f"{R}/out/v2/wx_{win}.pkl", "rb"))
def everyday_nodes(W, cfg):
    st = W["st"].copy(); c0 = pd.Timestamp(W["meta"]["centre"]); nodes = []
    st["k"] = (pd.to_datetime(st.day) - c0).dt.days
    if cfg["regions"]: st = st[st.region.isin(cfg["regions"])]
    st["abs_z"] = st.tmax_z.abs()
    for r in st.itertuples():
        t0 = r.k * 1440.0 + 360.0; daily = r.ghcn_tmax if np.isfinite(r.ghcn_tmax) else r.ncei_tmax
        corr = 1 + int(np.isfinite(daily) and np.isfinite(r.asos_tmax) and abs(daily - r.asos_tmax) <= 2.0)
        nodes.append(dict(id=f"S.{r.st}.{r.k:+d}", dom="stn", kind="clear", lon=float(r.lon), lat=float(r.lat), z=0.0, t0=t0, t1=t0 + 360.0, nov=None, corr=corr, text=None,
                          st=r.st, k=int(r.k), day=r.day, region=r.region, tmax_z=float(r.tmax_z) if np.isfinite(r.tmax_z) else np.nan, abs_z=float(r.abs_z) if np.isfinite(r.abs_z) else np.nan))
    ok = np.array([np.isfinite(n["abs_z"]) for n in nodes])
    if cfg["nov_mode"] == "abs_z":
        v = np.array([n["abs_z"] if np.isfinite(n["abs_z"]) else np.nan for n in nodes]); p = np.full(len(nodes), 0.5); p[ok] = BC.pct(v[ok])
    else: p = np.full(len(nodes), np.nan)
    if cfg["shuffle_nov"] and cfg["nov_mode"] == "abs_z":      # NULL: permute novelty among station nodes of the same day (positions/times kept)
        rng = np.random.default_rng(7000 + cfg["shuffle_seed"]); ks = np.array([n["k"] for n in nodes])
        for k in np.unique(ks):
            ix = np.where(ks == k)[0]; p[ix] = p[ix][rng.permutation(len(ix))]
    for n, q in zip(nodes, p): n["nov"] = None if np.isnan(q) else float(q)
    if cfg["use_afd"]:
        for a in W["afd"]:
            k = (pd.Timestamp(a["day"]) - c0).days; t0 = k * 1440.0 - 120.0
            nodes.append(dict(id=f"A.{a['wfo']}.{k:+d}", dom="afd", kind="clear", lon=a["lon"], lat=a["lat"], z=0.0, t0=t0, t1=t0 + 180.0, nov=None, corr=1, text=a["text"][:cfg["max_afd_chars"]], wfo=a["wfo"], k=int(k), day=a["day"], bits=a["bits"], rho_Z=a["rho_Z"], rho_R=a["rho_R"], LZn=a["LZn"]))
    return nodes
def everyday_edges(nodes, cfg, W):
    E = []; hav = BC.hav_km; S = [n for n in nodes if n["dom"] == "stn"]; A = [n for n in nodes if n["dom"] == "afd"]
    by = {(n["st"], n["k"]): n for n in S}; tm = {(r.st, r.day): (r.ghcn_tmax if np.isfinite(r.ghcn_tmax) else (r.ncei_tmax if np.isfinite(r.ncei_tmax) else r.asos_tmax)) for r in W["st"].itertuples()}
    for n in S:
        m = by.get((n["st"], n["k"] + 1))
        if m:
            E.append(dict(a=n["id"], b=m["id"], type="provenance", note="R10 same station, consecutive days"))
            d = abs(tm[(m["st"], m["day"])] - tm[(n["st"], n["day"])])
            if d >= cfg["chg_c"]: E.append(dict(a=n["id"], b=m["id"], type="contradict", note=f"R12 same station, consecutive days, |dTmax| >= {cfg['chg_c']} C"))
    for i, a in enumerate(S):
        for b in S[i + 1:]:
            if a["k"] == b["k"] and hav(a["lon"], a["lat"], b["lon"], b["lat"]) <= cfg["st_link_km"]: E.append(dict(a=a["id"], b=b["id"], type="provenance", note=f"R11 stations within {cfg['st_link_km']:.0f} km, same day"))
    ab = {(n["wfo"], n["k"]): n for n in A}
    for n in A:
        m = ab.get((n["wfo"], n["k"] + 1))
        if m: E.append(dict(a=n["id"], b=m["id"], type="same_lever", note="R13 same WFO AFD, consecutive days"))
    return E
def assemble(name, nodes, edges, cfg, lonlat0=None, base_info=None):
    W = cfg["W_LEVY"]; c = BC.Case(); lon_c, lat_c = lonlat0 or (np.mean([n["lon"] for n in nodes]), np.mean([n["lat"] for n in nodes]))
    t_rank = np.lexsort((np.arange(len(nodes)), [n["t0"] for n in nodes])).argsort() / max(1, len(nodes) - 1)
    for n, r in zip(nodes, t_rank):
        if n["nov"] is None: n["nov"] = float(r)
    c.name = name; c.ids = [n["id"] for n in nodes]; c.N = len(nodes); c.node = {n["id"]: n for n in nodes}; c.kind = [n["kind"] for n in nodes]
    c.levy_base = np.array([W[k] / 14.0 for k in c.kind]); c.nov = np.array([n["nov"] for n in nodes]); c.corr = np.array([float(n["corr"]) for n in nodes])
    c.anchor = np.full((c.N, 3), np.nan); c.place = {}
    for i, n in enumerate(nodes): c.anchor[i] = np.append(BC.km_xy(n["lon"], n["lat"], lon_c, lat_c), n["z"]); c.place[n["id"]] = (round(n["lon"], 3), round(n["lat"], 3))
    c.float_center = np.zeros(3); c.rs = cfg["rs"]; c.tau = cfg["tau"]; c.zs = cfg["zs"]; c.unit_t = "min"; c.unit_s = "m"
    c.t0 = np.array([n["t0"] for n in nodes], float); c.t1 = np.array([n["t1"] for n in nodes], float); c.t_basis = {n["id"]: "observation/product interval (UTC, minutes since 12Z of window centre day D)" for n in nodes}
    c.text = [n["text"] for n in nodes]; c.synthetic = [False] * c.N; c.wires = []; c.wire_xyz = None; c.overlap_rule = dict(r=30000.0, tau=45.0, zs=cfg["zs"])
    c.AGREE = dict(BC.AGREE); c.MESH_AGREE = {"support"}; c.repair_rule = False; c.lonlat0 = (lon_c, lat_c); c.cfg = cfg; c.edges = edges
    c.info = dict(n_by_dom={d: sum(1 for n in nodes if n["dom"] == d) for d in set(n["dom"] for n in nodes)}, n_edges={t: sum(1 for e in edges if e["type"] == t) for t in set(e["type"] for e in edges)})
    return c
def build_wx_case(win, mode="everyday", cfg=None):
    cfg = dict(WX_CFG, **(cfg or {})); W = load_wx(win); en = everyday_nodes(W, cfg); ee = everyday_edges(en, cfg, W)
    if mode == "everyday": return assemble(f"{win}_everyday", en, ee, cfg)
    base = BC.build_case(BC.load_day(win), {}, seed=0)      # the unchanged severe case
    sev = [base.node[i] for i in base.ids]
    return assemble(f"{win}_mixed", sev + en, list(base.edges) + ee, cfg, lonlat0=base.lonlat0)
if __name__ == "__main__":
    import time
    for w, m in (("E4", "everyday"), ("E4", "mixed"), ("O05", "everyday")):
        c = build_wx_case(w, m); print(w, m, c.N, c.info)
