"""Build one ecosystem Case per study day from the parsed public data. All rules below are declared in advance (CASE_CFG) and every one is a parameter.
Kinds are assigned from SOURCE CLASS only (never from outcomes). No typed edge ever joins an environment node to a report/warning/outlook/watch node:
environment and observations can only meet through emergent space-time proximity, shared foraging and linguistic neighbours."""
import sys, os, pickle, json, copy
import numpy as np
from shapely import wkt
from shapely.geometry import Point
sys.path.insert(0, "/workspace/ecosystem")
class Case: pass
CASE_CFG = dict(
    env_top=12, env_rand=8,            # per HRRR cycle: top-composite blocks + seeded random draw from remaining blocks with MLCAPE>100 (so the sample spans weak and strong environments)
    domain_pad_km=100.0,               # active domain = bbox of the day's outlook categories >= SLGT at the first (13Z) issuance, padded
    tor_link_km=25.0, tor_link_min=45.0, tor_max=24,   # Reduce: single-linkage merge of NCEI tornado records into 'tornado clusters'
    cell_km=60.0, cell_min=60, hw_max=10,              # hail/wind LSRs binned to 60 km x 60 min cells, top-N by count
    warn_max=16, outlook_min_dn=4, watch_max=6, mcd_max=12,   # stride-sampled where more exist; SLGT=4 .. HIGH=8
    rs=120000.0, tau=120.0, zs=10.0,     # r_s (m), tau (min), vertical scale (z/r_s*zs)
    env_seed=0, env_shuffle=False, drop_doms=[],   # drop_doms: dom classes withheld (blind run withholds tor, hw, warn)
        # env_shuffle=True -> permuted-environment NULL (attributes shuffled over env nodes, positions/times kept)
    W_LEVY=dict(clear=1, detach=7, fail=2, colonize=14, exit=4, extract=4),
)
AGREE = {"support": 1.0, "same_lever": 0.4, "provenance": 0.4, "neutral": 0.2}
def km_xy(lon, lat, lon0, lat0): return np.array([(lon - lon0) * np.cos(np.radians(lat0)) * 111.32, (lat - lat0) * 110.57]) * 1000.0
def hav_km(lo1, la1, lo2, la2):
    p = np.pi / 180; a = np.sin((la2 - la1) * p / 2) ** 2 + np.cos(la1 * p) * np.cos(la2 * p) * np.sin((lo2 - lo1) * p / 2) ** 2; return 12742 * np.arcsin(np.sqrt(a))
def pct(a):
    r = np.argsort(np.argsort(a)); return r / max(1, len(a) - 1)
def domain_bbox(D, cfg):
    o = D["outlook"][0]; g = [wkt.loads(c["geom"]) for c in o["cats"] if c["dn"] >= cfg["outlook_min_dn"]] or [wkt.loads(c["geom"]) for c in o["cats"]]
    b = np.array([x.bounds for x in g]); pad = cfg["domain_pad_km"] / 111.0
    return b[:, 0].min() - pad, b[:, 1].min() - pad, b[:, 2].max() + pad, b[:, 3].max() + pad
def outlook_cat_at(D, lon, lat, k):
    """Baseline helper: highest categorical outlook DN covering the point in issuance k (0 if none)."""
    best = 0; p = Point(lon, lat)
    for c in D["outlook"][k]["cats"]:
        if c["dn"] > best and wkt.loads(c["geom"]).contains(p): best = c["dn"]
    return best
def build_case(D, cfg=None, seed=0):
    cfg = dict(CASE_CFG, **(cfg or {})); rng = np.random.default_rng(1000 + seed); rng_null = np.random.default_rng(5000 + cfg["env_seed"] + seed); W = cfg["W_LEVY"]
    lo0, la0, lo1, la1 = domain_bbox(D, cfg); nodes = []; info = {}
    def add(nid, dom, kind, lon, lat, z, t0, t1, nov=None, corr=1, text=None, **kw):
        nodes.append(dict(id=nid, dom=dom, kind=kind, lon=lon, lat=lat, z=z, t0=t0, t1=t1, nov=nov, corr=corr, text=text, **kw))
    # --- ENV (HRRR analysis blocks) ---
    for ci, B in enumerate(D["env"]):
        m = (B["lon"] >= lo0) & (B["lon"] <= lo1) & (B["lat"] >= la0) & (B["lat"] <= la1) & np.isfinite(B["mlcape"])
        ii = np.argwhere(m); f = {k: B[k][m] for k in ("mlcape", "mlcin", "srh1", "srh3", "shr6", "shr1", "lcl_agl", "stp", "stp_mean", "refc", "uh02", "uh25", "lat", "lon") if k in B}
        for k in ("uh02", "uh25"):
            if k not in f: f[k] = np.zeros(m.sum(), "f4")
        comp = (pct(f["mlcape"]) * pct(np.clip(f["srh1"], 0, None)) * pct(f["shr6"])) ** (1 / 3.0); order = np.argsort(-comp); top = list(order[:cfg["env_top"]])
        rest = [k for k in order[cfg["env_top"]:] if f["mlcape"][k] > 100]; pick = top + (list(rng.choice(rest, size=min(cfg["env_rand"], len(rest)), replace=False)) if rest else [])
        pc = {"cape": pct(f["mlcape"]), "srh1": pct(f["srh1"]), "shr6": pct(f["shr6"])}
        for k in pick:
            dom = max(pc, key=lambda q: pc[q][k]); z = {"cape": 1500.0, "srh1": 500.0, "shr6": 3000.0}[dom]
            add(f"E.c{int(B['t_min'] / 60) % 24:02d}.{ii[k][0]:03d}_{ii[k][1]:03d}", "env", "clear", float(f["lon"][k]), float(f["lat"][k]), z, B["t_min"], B["t_min"], nov=float(comp[k]), corr=1,
                cyc=ci, blk=(int(ii[k][0]), int(ii[k][1])), **{q: float(f[q][k]) for q in ("mlcape", "mlcin", "srh1", "srh3", "shr6", "shr1", "lcl_agl", "stp", "stp_mean", "refc", "uh02", "uh25")}, comp=float(comp[k]))
    envn = [n for n in nodes if n["dom"] == "env"]
    if cfg["env_shuffle"]:      # NULL: permute the ingredient attributes (not positions/times) among env nodes of the same cycle
        for ci in range(3):
            g = [n for n in envn if n["cyc"] == ci]; perm = rng_null.permutation(len(g)); keys = ("mlcape", "mlcin", "srh1", "srh3", "shr6", "shr1", "lcl_agl", "stp", "stp_mean", "refc", "uh02", "uh25", "comp", "nov", "z")
            old = [{k: n[k] for k in keys} for n in g]
            for n, p in zip(g, perm): n.update(old[p])
    # --- TORNADO clusters (NCEI records, single-linkage) ---
    T = sorted(D["tor"], key=lambda x: x["t0"]); par = list(range(len(T)))
    def fnd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            if T[j]["t0"] - T[i]["t0"] > cfg["tor_link_min"] * 3: break
            if abs(T[j]["t0"] - T[i]["t0"]) <= cfg["tor_link_min"] and hav_km(T[i]["lon0"], T[i]["lat0"], T[j]["lon0"], T[j]["lat0"]) <= cfg["tor_link_km"]: par[fnd(j)] = fnd(i)
    cl = {}
    for i in range(len(T)): cl.setdefault(fnd(i), []).append(T[i])
    cls = sorted(cl.values(), key=lambda g: (-len(g), g[0]["t0"]))[:cfg["tor_max"]]; lsr_t = [x for x in D["lsr"] if x["kind"] == "tor"]
    for k, g in enumerate(sorted(cls, key=lambda g: g[0]["t0"])):
        lon = float(np.mean([x["lon0"] for x in g])); lat = float(np.mean([x["lat0"] for x in g])); t0 = min(x["t0"] for x in g); t1 = max(x["t1"] for x in g)
        corr = 1 + int(any(abs(x["t"] - t0) <= 60 and hav_km(x["lon"], x["lat"], lon, lat) <= 40 for x in lsr_t))
        efs = [x["ef"] for x in g]; add(f"T.{k:02d}", "tor", "colonize", lon, lat, 0.0, t0, t1, corr=corr, n_rec=len(g), efmax=max([e for e in efs if e.startswith("EF")] or ["EFU"]), tracks=[(x["lon0"], x["lat0"], x["lon1"], x["lat1"]) for x in g], length=float(sum(x["length"] for x in g)))
    # --- hail/wind LSR cells ---
    cells = {}
    for x in D["lsr"]:
        if x["kind"] == "tor": continue
        if not (lo0 <= x["lon"] <= lo1 and la0 <= x["lat"] <= la1): continue
        xy = km_xy(x["lon"], x["lat"], lo0, la0) / 1000.0; key = (int(xy[0] // cfg["cell_km"]), int(xy[1] // cfg["cell_km"]), int(x["t"] // cfg["cell_min"]), x["kind"]); cells.setdefault(key, []).append(x)
    for k, (key, g) in enumerate(sorted(cells.items(), key=lambda kv: -len(kv[1]))[:cfg["hw_max"]]):
        add(f"H.{key[3][0]}{k:02d}", "hw", "clear", float(np.mean([x["lon"] for x in g])), float(np.mean([x["lat"] for x in g])), 0.0, float(min(x["t"] for x in g)), float(max(x["t"] for x in g)), corr=1, n_rec=len(g), hwkind=key[3])
    # --- TOR warnings (stride sample) ---
    Wn = D["warn_to"]; st = max(1, int(np.ceil(len(Wn) / cfg["warn_max"]))); Wn = Wn[::st][:cfg["warn_max"]]
    for k, w in enumerate(Wn): add(f"W.{k:02d}", "warn", "extract", w["lon"], w["lat"], 0.0, w["t0"], w["t1"], corr=1, wfo=w["wfo"], etn=w["etn"], tag=w["tag"])
    # --- outlook category nodes (per issuance, >= SLGT) ---
    for k, o in enumerate(D["outlook"]):
        for c in o["cats"]:
            if c["dn"] >= cfg["outlook_min_dn"]: add(f"O.{o['hhmm']}.{c['label']}", "outlook", "extract", c["lon"], c["lat"], 0.0, o["issue"] if o["issue"] is not None else 60.0, 1440.0 if k < 3 else 1440.0 + 720, corr=1, issue_k=k, label=c["label"], dn=c["dn"])
    Wt = [w for w in D["watch"] if w["type"] == "TOR"] or D["watch"]; st = max(1, int(np.ceil(len(Wt) / cfg["watch_max"])))
    for k, w in enumerate(Wt[::st][:cfg["watch_max"]]): add(f"K.{w['num']}", "watch", "extract", w["lon"], w["lat"], 0.0, w["t0"], w["t1"], corr=1, ptor2=w["ptor2"], ptor_ef2=w["ptor_ef2"], pds=w["pds"], wtype=w["type"])
    M = D["mcd"]; st = max(1, int(np.ceil(len(M) / cfg["mcd_max"])))
    for m in M[::st][:cfg["mcd_max"]]: add(f"M.{m['num']:04d}", "mcd", "clear", m["lon"], m["lat"], 0.0, m["t0"], m["t0"] + 90.0, corr=1, text=m["text"], num=m["num"])
    nodes = [n for n in nodes if n['dom'] not in cfg['drop_doms']]
    # novelty for non-env nodes = rank of origin time among ALL nodes (Peterson convention); env nodes use their composite percentile
    t_rank = np.lexsort((np.arange(len(nodes)), [n["t0"] for n in nodes])).argsort() / max(1, len(nodes) - 1)
    for n, r in zip(nodes, t_rank):
        if n["nov"] is None: n["nov"] = float(r)
    lon_c = np.mean([n["lon"] for n in nodes if n["lon"] is not None]); lat_c = np.mean([n["lat"] for n in nodes if n["lat"] is not None])
    c = Case(); c.name = D["meta"]["id"]; c.ids = [n["id"] for n in nodes]; c.N = len(nodes); c.node = {n["id"]: n for n in nodes}; c.kind = [n["kind"] for n in nodes]
    c.levy_base = np.array([W[k] / 14.0 for k in c.kind]); c.nov = np.array([n["nov"] for n in nodes]); c.corr = np.array([float(n["corr"]) for n in nodes])
    c.anchor = np.full((c.N, 3), np.nan); c.place = {}
    for i, n in enumerate(nodes):
        if n["lon"] is not None: c.anchor[i] = np.append(km_xy(n["lon"], n["lat"], lon_c, lat_c), n["z"]); c.place[n["id"]] = (round(n["lon"], 3), round(n["lat"], 3))
    c.float_center = np.zeros(3); c.rs = cfg["rs"]; c.tau = cfg["tau"]; c.zs = cfg["zs"]; c.unit_t = "min"; c.unit_s = "m"
    c.t0 = np.array([n["t0"] for n in nodes], float); c.t1 = np.array([n["t1"] for n in nodes], float); c.t_basis = {n["id"]: "product/observation interval (UTC, minutes since 12Z)" for n in nodes}
    c.text = [n["text"] for n in nodes]; c.synthetic = [False] * c.N; c.wires = []; c.wire_xyz = None; c.overlap_rule = dict(r=30000.0, tau=45.0, zs=cfg["zs"])
    c.AGREE = dict(AGREE); c.MESH_AGREE = {"support"}; c.repair_rule = False; c.lonlat0 = (lon_c, lat_c); c.cfg = cfg
    E = []; byid = {n["id"]: n for n in nodes}
    def dkm(a, b): return hav_km(a["lon"], a["lat"], b["lon"], b["lat"]) if a["lon"] is not None and b["lon"] is not None else 1e9
    # typed-edge rules (declared in advance)
    en = [n for n in nodes if n["dom"] == "env"]
    for i, a in enumerate(en):
        for b in en[i + 1:]:
            if a["cyc"] == b["cyc"] and dkm(a, b) <= 50: E.append(dict(a=a["id"], b=b["id"], type="provenance", note="R1 same HRRR cycle, blocks within 50 km (continuity of one model field)"))
            elif a["blk"] == b["blk"] and abs(a["cyc"] - b["cyc"]) == 1:
                E.append(dict(a=a["id"], b=b["id"], type="provenance", note="R2 same block, consecutive cycles"))
                if (a["stp"] >= 1.0) != (b["stp"] >= 1.0) and abs(a["stp"] - b["stp"]) >= 1.0: E.append(dict(a=a["id"], b=b["id"], type="contradict", note="R3 STP>=1 appears/disappears between consecutive cycles at the same block"))
    tn = [n for n in nodes if n["dom"] == "tor"]
    for i, a in enumerate(tn):
        for b in tn[i + 1:]:
            if dkm(a, b) <= 80 and abs(a["t0"] - b["t0"]) <= 120: E.append(dict(a=a["id"], b=b["id"], type="same_lever", note="R4 tornado clusters within 80 km and 120 min (same system)"))
    wn = [n for n in nodes if n["dom"] == "warn"]
    for i, a in enumerate(wn):
        for b in wn[i + 1:]:
            if a["wfo"] == b["wfo"]: E.append(dict(a=a["id"], b=b["id"], type="same_lever", note="R5 same issuing office"))
    on = [n for n in nodes if n["dom"] == "outlook"]
    for a in on:
        for b in on:
            if a["id"] >= b["id"]: continue
            if a["issue_k"] == b["issue_k"] and abs(a["dn"] - b["dn"]) == 1: E.append(dict(a=a["id"], b=b["id"], type="support", note="R6 adjacent categories of the same issuance (nested)"))
            if a["label"] == b["label"] and abs(a["issue_k"] - b["issue_k"]) == 1:
                if dkm(a, b) > 150: E.append(dict(a=a["id"], b=b["id"], type="contradict", note="R7 same category, consecutive issuances, centroid shift > 150 km"))
                else: E.append(dict(a=a["id"], b=b["id"], type="same_lever", note="R8 same category, consecutive issuances"))
    mn = [n for n in nodes if n["dom"] == "mcd"]
    for a, b in zip(mn[:-1], mn[1:]):
        E.append(dict(a=a["id"], b=b["id"], type="same_lever", note="R9 consecutive mesoscale discussions"))
    c.edges = E; c.info = dict(bbox=(lo0, la0, lo1, la1), n_by_dom={d: sum(1 for n in nodes if n["dom"] == d) for d in set(n["dom"] for n in nodes)}, n_edges={t: sum(1 for e in E if e["type"] == t) for t in set(e["type"] for e in E)})
    return c
def load_day(i): return pickle.load(open(f"/workspace/weather-eco/out/day_{i}.pkl", "rb"))
if __name__ == "__main__":
    for i in ["E1", "E4", "C1"]:
        c = build_case(load_day(i)); print(i, c.N, c.info, c.lonlat0)
