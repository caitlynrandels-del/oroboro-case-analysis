#!/usr/bin/env python3
"""3-D rock-salt mesh pass (t113u). SPECULATIVE STRUCTURAL MAPPING ONLY. No verdict.
Her NaCl polarity rule (oro_mesh.PolarityMesh, unchanged): Genesis = Na(+1); charges by BFS 2-colouring from Genesis; an edge locks iff its endpoints
have opposite charge; odd loops stay frustrated. Her code has NO coordinates, so the 3-D geometry here is an explicit, labelled addition:
cubic lattice sites (i,j,k); nearest-neighbour bonds are 'lattice' edges (opposite charge required, i.e. the rock-salt rule); on a perfect lattice her
BFS reproduces the NaCl checkerboard with 0 frustration (checked). Axes: x = east (km, 2-km cells) , y = north (km, 2-km cells), z = ordinal time window.
Two embeddings: L1 parity-matched (site charge = the claim's pass-2 mesh charge), L2 natural (nearest free site, charge unconstrained)."""
import sys, json, math, itertools
D = "/workspace/oroboro-research/state_summary/peterson_pass/"; sys.path.insert(0, D)
import numpy as np, networkx as nx
import nodes_p as NP, overlay_p as OV, peterson_pass as PP
GEO = json.load(open(D + "maps/geo_measurements.json"))["coords"]
LON0, LAT0 = -122.405, 37.845; COS = math.cos(math.radians(37.89)); CELL = 2.0
def cell(lon, lat): return int(math.floor((lon - LON0) * 111.32 * COS / CELL)), int(math.floor((lat - LAT0) * 110.57 / CELL))
BROOKS_C = (-122.36235, 37.8978); CONNER = (GEO["point_isabel"][0] + 0.0004, GEO["point_isabel"][1] + 0.0085)
PLACE = {"G.berkeley_marina": GEO["berkeley_marina"], "G.brooks_area": BROOKS_C, "G.laci_recovery": GEO["point_isabel"], "G.conner_recovery": CONNER,
         "G.cheng_path": GEO["brooks_south_tip"], "G.feagin_origin": GEO["albany_bulb"]}
CELLS = {g: cell(*p) for g, p in PLACE.items()}
IMAX = max(c[0] for c in CELLS.values()); JMAX = max(c[1] for c in CELLS.values())
CELLS["G.warehouse"] = (IMAX + 3, 1); CELLS["G.home"] = (IMAX + 3, 3)         # Modesto: off-scale east column (labelled, schematic)
PRIORITY = ["G.laci_recovery", "G.conner_recovery", "G.cheng_path", "G.feagin_origin", "G.brooks_area", "G.berkeley_marina", "G.warehouse", "G.home"]
DOMJ = dict(trial=0, phone=1, vehicle=2, tarp=3, claim=4, disposition=5, party=6, open=7)
DOC_I = -2; SPINE_I = -3
OVERRIDE = {"T.cement": "G.home"}      # 3-D pass only: concrete chunks were found in the boat cover in the backyard sheds (opinion), i.e. at the residence
WIN = list(OV.TL)                                                                # w1..w8 -> k = 0..7
def window_of(nid, origin):
    ev = [i for i, (t, (lab, kind, mem)) in enumerate(OV.TL.items()) if nid in mem and kind == "event"]
    if ev: return ev[0]
    rc = [i for i, (t, (lab, kind, mem)) in enumerate(OV.TL.items()) if nid in mem and kind == "record"]
    if rc: return rc[0]
    d = origin[:10]
    for i, lim in enumerate(["2002-12-19", "2002-12-26", "2003-01-01", "2003-02-28", "2003-12-31", "2005-12-31", "2021-12-31", "2099-01-01"]):
        if d <= lim: return i
def targets():
    allN = NP.N + OV.N; T = {}; basis = {}
    for n in allN:
        nid = n["id"]
        if nid.startswith("G."): c = CELLS[nid]; T[nid] = (c[0], c[1], -1); basis[nid] = "map anchor on the z=-1 map floor"; continue
        if nid.startswith("TL."): T[nid] = (SPINE_I, 0, WIN.index(nid)); basis[nid] = "time spine"; continue
        g = OVERRIDE.get(nid) or next((x for x in PRIORITY if nid in OV.G[x][1]), None); k = window_of(nid, n["origin"])
        if g: c = CELLS[g]; T[nid] = (c[0], c[1], k); basis[nid] = f"x,y from {g}; z = window {k}"
        else: T[nid] = (DOC_I, DOMJ[n["domain"]], k); basis[nid] = f"non-spatial: document band, y = domain ({n['domain']}); z = window {k}"
    return T, basis
def embed(T, charges=None, match=False):
    occ = {}; pos = {}
    for nid in sorted(T, key=lambda x: (x.startswith("G."), x)):
        i0, j0, k0 = T[nid]; best = None
        for r in range(0, 12):
            for di, dj, dk in itertools.product(range(-r, r + 1), repeat=3):
                if abs(di) + abs(dj) + abs(dk) != r: continue
                s = (i0 + di, j0 + dj, k0 + dk)
                if s in occ: continue
                if match:
                    want = charges.get(nid, 1); ch = 1 if (s[0] + s[1] + s[2]) % 2 else -1       # odd parity site = +1 (Genesis +1 bonded to origin site)
                    if ch != want: continue
                cost = 3 * abs(dk) + abs(di) + abs(dj)
                if best is None or cost < best[0]: best = (cost, s)
            if best and best[0] <= 3 * r: break
        occ[best[1]] = nid; pos[nid] = best[1]
    return pos, occ
def lattice_edges(pos, occ):
    E = []
    for s, a in occ.items():
        for d in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
            t = (s[0] + d[0], s[1] + d[1], s[2] + d[2])
            if t in occ: E.append(dict(a=a, b=occ[t], type="lattice", note="nearest-neighbour bond on the " + "xyz"[d.index(1)] + "-axis (rock-salt rule: opposite charge required)"))
    return E
def signed_graph(E):
    """sign product convention: +1 = endpoints must share charge (support = two opposite hops), -1 = must differ (contradict, lattice)."""
    G = nx.Graph(); par = []
    for e in E:
        if e["type"] not in ("support", "contradict", "lattice"): continue
        sg = 1 if e["type"] == "support" else -1
        if G.has_edge(e["a"], e["b"]): par.append((e["a"], e["b"], G[e["a"]][e["b"]]["s"], sg, G[e["a"]][e["b"]]["t"], e["type"]))
        else: G.add_edge(e["a"], e["b"], s=sg, t=e["type"])
    return G, par
def loops(E, maxlen=6):
    G, par = signed_graph(E); out = []
    for a, b, s1, s2, t1, t2 in par:
        out.append(dict(len=2, nodes=[a, b], kinds=[t1, t2], frustrated=(s1 * s2 < 0)))
    for cyc in nx.simple_cycles(G, length_bound=maxlen):
        pr = 1; kinds = []
        for u, v in zip(cyc, cyc[1:] + cyc[:1]): pr *= G[u][v]["s"]; kinds.append(G[u][v]["t"])
        out.append(dict(len=len(cyc), nodes=cyc, kinds=kinds, frustrated=(pr < 0)))
    return out
def frustration_index_ub(E, iters=60000, seed=7):
    """upper bound on the frustration index (min unsatisfied polar relations) by simulated annealing from several starts, also seeded with her BFS colouring."""
    G, par = signed_graph(E); rng = np.random.default_rng(seed)
    nodes = list(G.nodes); idx = {n: i for i, n in enumerate(nodes)}
    edges = [(idx[u], idx[v], d["s"]) for u, v, d in G.edges(data=True)] + [(idx[a], idx[b], s2) for a, b, s1, s2, t1, t2 in par]
    adj = [[] for _ in nodes]
    for u, v, s in edges: adj[u].append((v, s)); adj[v].append((u, s))
    def unsat(x): return sum(1 for u, v, s in edges if x[u] * x[v] != s)
    best = 10**9
    for r in range(8):
        x = rng.choice([-1, 1], size=len(nodes)); cur = unsat(x)
        for t in range(iters):
            T = max(0.05, 1.5 * (1 - t / iters)); u = int(rng.integers(len(nodes)))
            d = sum((-1 if x[u] * x[v] != s else 1) for v, s in adj[u])      # change in unsat if u flips
            if d <= 0 or rng.random() < math.exp(-d / T): x[u] *= -1; cur += d
            if cur < best: best = cur
    return int(best)
def consensus_clusters(edge_lock, node_ids):
    G = nx.Graph(); G.add_nodes_from(node_ids)
    for e in edge_lock:
        if e["locked"] and e["type"] in ("support", "contradict", "lattice"): G.add_edge(e["a"], e["b"])
    comps = sorted((sorted(c) for c in nx.connected_components(G)), key=lambda c: -len(c))
    return comps
def run_all():
    base = json.load(open(D + "peterson_pass2_result.json"))["P2_A_overlay_warm"]
    charges = base["mesh"]["charges"]; warm = {n["id"]: n["levy_w"] for n in base["nodes"]}
    T, basis = targets(); out = {"targets": {k: list(v) for k, v in T.items()}, "basis": basis, "cells": {k: list(v) for k, v in CELLS.items()}}
    claim_E = [dict(e) for e in PP.edges_p.E] + [dict(e) for e in PP.overlay_p.E]
    out["pass1_loops"] = None
    for name, match in (("L1_parity_matched", True), ("L2_natural", False)):
        pos, occ = embed(T, charges, match); LE = lattice_edges(pos, occ)
        disp = {n: sum(abs(a - b) for a, b in zip(pos[n], T[n])) for n in T}
        for tag, wm in (("warm", warm), ("cold", None)):
            r = PP.run("A", overlay=True, warm=wm, lattice=LE)
            out[f"{name}_{tag}"] = dict(result=r)
        out[name] = dict(pos={k: list(v) for k, v in pos.items()}, lattice_edges=LE, displacement=disp, n_lattice=len(LE))
        Eall = claim_E + LE
        lp = loops(Eall, 6); out[name]["loops"] = lp; out[name]["frustration_index_ub"] = frustration_index_ub(Eall)
    # references: pass 1 (2-D graph) and pass 2 (overlay, 2-D) loop analyses
    out["pass1_loops"] = loops([dict(e) for e in PP.edges_p.E], 6); out["pass1_fi"] = frustration_index_ub([dict(e) for e in PP.edges_p.E])
    out["pass2_loops"] = loops(claim_E, 6); out["pass2_fi"] = frustration_index_ub(claim_E)
    return out
if __name__ == "__main__":
    out = run_all(); json.dump(out, open(D + "peterson_3d_result.json", "w"), indent=1, ensure_ascii=False)
    for k in ("L1_parity_matched", "L2_natural"):
        for tag in ("warm", "cold"):
            r = out[f"{k}_{tag}"]["result"]
            print(k, tag, "iters", r["iterations"], r["status"].split(" (")[0], "gates", {x: sum(1 for n in r["nodes"] if n["gate"] == x) for x in ("commit", "buffer", "recycle")}, "frustrated edges", len(r["mesh"]["frustrated"]), "clusters", len(r["clusters"]))
        lp = out[k]["loops"]; print("  lattice bonds", out[k]["n_lattice"], "loops<=6", len(lp), "frustrated loops", sum(1 for l in lp if l["frustrated"]), "FI ub", out[k]["frustration_index_ub"], "mean displacement", np.mean(list(out[k]["displacement"].values())))
    print("pass1 loops", len(out["pass1_loops"]), sum(1 for l in out["pass1_loops"] if l["frustrated"]), "FI", out["pass1_fi"], "| pass2", len(out["pass2_loops"]), sum(1 for l in out["pass2_loops"] if l["frustrated"]), "FI", out["pass2_fi"])
