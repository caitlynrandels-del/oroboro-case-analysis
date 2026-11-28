#!/usr/bin/env python3
"""Topo-placed rerun (t115u): pass 1, overlay pass 2 and the 3-D mesh pass with DEM-placed coordinates, full recursive loop each time.
SPECULATIVE path tracing only; no verdict. The hub sees topography only through (a) which lattice sites nodes occupy and (b) neutral
'colocated_topo' edges between Bay anchors that lie within NEAR_KM of each other in real UTM distance (labelled glue)."""
import sys, json, math, itertools
D = "/workspace/oroboro-research/state_summary/peterson_pass/"; sys.path.insert(0, D)
import numpy as np
import peterson_pass as PP, mesh3d as M, overlay_p as OV, nodes_p as NP
from pyproj import Transformer
TS = json.load(open(D + "topo/topo_samples.json")); P = TS["points"]
UTM = Transformer.from_crs("EPSG:4269", "EPSG:26910", always_xy=True)
NEAR_KM = 2.5; CELL_KM = 1.0
E0, N0 = UTM.transform(-122.415, 37.855)
ANCH = {"G.berkeley_marina": "berkeley_marina", "G.brooks_area": "brooks_centre", "G.laci_recovery": "point_isabel", "G.conner_recovery": "conner_mark",
        "G.cheng_path": "cheng_anchor", "G.feagin_origin": "albany_bulb"}
def cellT(k): p = P[k]; return int(math.floor((p["utm_e"] - E0) / 1000 / CELL_KM)), int(math.floor((p["utm_n"] - N0) / 1000 / CELL_KM))
def band(z):                       # depth band from the DEM value at the anchor (NAVD88 m)
    return 0 if z < -3 else 1 if z < -1 else 2 if z < 1 else 3 if z < 10 else 4
BANDS = ["below -3 m", "-3 to -1 m", "-1 to +1 m (shoreline/intertidal)", "+1 to +10 m", "above +10 m"]
def topo_edges():
    E = []; ks = list(ANCH)
    for a, b in itertools.combinations(ks, 2):
        pa, pb = P[ANCH[a]], P[ANCH[b]]; d = math.hypot(pa["utm_e"] - pb["utm_e"], pa["utm_n"] - pb["utm_n"]) / 1000
        if d <= NEAR_KM: E.append(dict(a=a, b=b, type="colocated_topo", km=round(d, 2), note=f"structural: anchors {d:.2f} km apart on the DEM (<= {NEAR_KM} km); geometry only, not a drift path"))
    return E
def setup_cells(depth=False):
    C = {g: cellT(k) for g, k in ANCH.items()}; imax = max(c[0] for c in C.values())
    C["G.warehouse"] = (imax + 3, 1); C["G.home"] = (imax + 3, 3)
    M.CELLS.clear(); M.CELLS.update(C); M.DOC_I = -3; M.SPINE_I = -4
    return C
def targets_depth():
    T, basis = M.targets()
    for nid in list(T):
        g = nid if nid.startswith("G.") else (M.OVERRIDE.get(nid) or next((x for x in M.PRIORITY if nid in OV.G[x][1]), None))
        if g in ANCH: z = P[ANCH[g]]["cudem_m"]; T[nid] = (T[nid][0], T[nid][1], band(z)); basis[nid] = f"x,y from {g}; z = DEM depth band {band(z)} ({BANDS[band(z)]}, {z:.2f} m)"
        elif g in ("G.warehouse", "G.home") or nid.startswith("G."): T[nid] = (T[nid][0], T[nid][1], 3 if not nid.startswith("G.") else 3); basis[nid] = "Modesto column, off the DEM: z fixed at band 3 (labelled)"
    return T, basis
def geometry(pos, E):
    out = {}
    for t in ("contradict", "support", "same_lever", "provenance"):
        es = [e for e in E if e["type"] == t]; d = [sum(abs(a - b) for a, b in zip(pos[e["a"]], pos[e["b"]])) for e in es]
        out[t] = dict(n=len(es), adjacent=sum(1 for x in d if x == 1), same_layer=sum(1 for e in es if pos[e["a"]][2] == pos[e["b"]][2]),
                      same_column=sum(1 for e in es if pos[e["a"]][:2] == pos[e["b"]][:2]), mean_manhattan=float(np.mean(d)) if d else None)
    return out
def g3(r): return {k: sum(1 for n in r["nodes"] if n["gate"] == k) for k in ("commit", "buffer", "recycle")}
def brief(r): return dict(iters=r["iterations"], status=r["status"], period=r["period"], gates=g3(r), frustrated=[(f["a"], f["b"], f["type"]) for f in r["mesh"]["frustrated"]],
                          n_frustrated=len(r["mesh"]["frustrated"]), clusters=len(r["clusters"]), top=(r["clusters"][0]["hub"], round(r["clusters"][0]["share"], 3)) if r["clusters"] else None,
                          mesh=(r["mesh"]["mesh_nodes"], r["mesh"]["mesh_edges"], r["mesh"]["components_seeded_by_genesis"]), inversion_holds=r["mesh"]["inversion_holds"],
                          nexus=r["nexus"]["registered"], archive=r["nexus"]["archived_telemetry"], chronicles=r["transcriber"]["chronicles"], anon=r["transcriber"]["anonymous_log"],
                          sponge=r["sponge"], isolations=r["relay"]["isolations"], pg=(r["principles_gate"]["score_modifications_total"], r["principles_gate"]["vetoes_total"]),
                          maxp=max(h["pressure"] for h in r["history"]), contradictions=len(r["delta_reconciliation"]["contradictions"]), edge_types=r["edge_types"], levy_total=r["levy"]["total_weight"])
def rankc(r, ref):
    a = {n["id"]: n["levy_w"] for n in r["nodes"]}; b = {n["id"]: n["levy_w"] for n in ref["nodes"]}; ks = [k for k in a if k in b]
    from scipy.stats import spearmanr
    return float(spearmanr([a[k] for k in ks], [b[k] for k in ks]).correlation)
def gate_changes(r, ref):
    b = {n["id"]: n["gate"] for n in ref["nodes"]}; return [(n["id"], b[n["id"]], n["gate"]) for n in r["nodes"] if n["id"] in b and b[n["id"]] != n["gate"]]
def main():
    R1 = json.load(open(D + "peterson_pass_result.json"))["A_primary"]; R2 = json.load(open(D + "peterson_pass2_result.json")); R2w = R2["P2_A_overlay_warm"]; R2c = R2["P2_A_overlay_cold"]
    R3 = json.load(open(D + "peterson_3d_result.json"))
    out = {"topo_edges": topo_edges(), "near_km": NEAR_KM, "cell_km": CELL_KM, "bands": BANDS}
    TE = out["topo_edges"]
    # pass 1T: pass 1 carries no place (graph only), so topo placement cannot reach it; rerun to confirm
    p1 = PP.run("A"); out["pass1T"] = brief(p1); out["pass1T"]["identical_to_pass1"] = all(abs(a["levy_w"] - b["levy_w"]) < 1e-12 and a["gate"] == b["gate"] for a, b in zip(p1["nodes"], R1["nodes"]))
    warm = {n["id"]: n["levy_w"] for n in p1["nodes"]}
    p2w = PP.run("A", overlay=True, warm=warm, extra=TE); p2c = PP.run("A", overlay=True, extra=TE)
    out["pass2T_warm"] = brief(p2w) | dict(rank_vs_pass2=rankc(p2w, R2w), gate_changes_vs_pass2=gate_changes(p2w, R2w))
    out["pass2T_cold"] = brief(p2c) | dict(rank_vs_pass2=rankc(p2c, R2c), gate_changes_vs_pass2=gate_changes(p2c, R2c))
    charges = p2w["mesh"]["charges"]; warm2 = {n["id"]: n["levy_w"] for n in p2w["nodes"]}
    claimE = [dict(e) for e in PP.edges_p.E] + [dict(e) for e in PP.overlay_p.E] + TE
    out["cells"] = {k: list(v) for k, v in setup_cells().items()}
    variants = {"L1T_time": (M.targets, True), "L3D_depth": (targets_depth, True)}
    prev = {"L1T_time": R3["L1_parity_matched_warm"]["result"], "L3D_depth": R3["L1_parity_matched_warm"]["result"]}
    for name, (tf, match) in variants.items():
        T, basis = tf(); pos, occ = M.embed(T, charges, match); LE = M.lattice_edges(pos, occ)
        disp = {n: sum(abs(a - b) for a, b in zip(pos[n], T[n])) for n in T}
        res = {}
        for tag, wm in (("warm", warm2), ("cold", None)):
            r = PP.run("A", overlay=True, warm=wm, extra=TE, lattice=LE); res[tag] = r
            out[f"{name}_{tag}"] = brief(r) | dict(rank_vs_L1=rankc(r, prev[name]) if tag == "warm" else rankc(r, R3["L1_parity_matched_cold"]["result"]),
                                                   gate_changes_vs_L1=gate_changes(r, prev[name] if tag == "warm" else R3["L1_parity_matched_cold"]["result"]))
        Eall = claimE + LE; lp = M.loops(Eall, 6)
        lc = {}
        for l in lp:
            c = "pure_lattice" if set(l["kinds"]) == {"lattice"} else "pure_claim" if "lattice" not in l["kinds"] else "mixed"
            lc.setdefault(c, [0, 0]); lc[c][0] += 1; lc[c][1] += int(l["frustrated"])
        cl = M.consensus_clusters(res["warm"]["mesh"]["edge_lock"], list(T))
        out[name] = dict(targets={k: list(v) for k, v in T.items()}, basis=basis, pos={k: list(v) for k, v in pos.items()}, lattice_edges=LE, n_bonds=len(LE),
                         displaced=sum(1 for v in disp.values() if v), mean_disp=float(np.mean(list(disp.values()))), max_disp=int(max(disp.values())),
                         loops_n=len(lp), loops_frustrated=sum(1 for l in lp if l["frustrated"]), loop_classes=lc, frustrated_loops=[l for l in lp if l["frustrated"]],
                         fi_ub=M.frustration_index_ub(Eall), clusters_n=len(cl), clusters_sizes=[len(c) for c in cl[:6]], geometry=geometry(pos, claimE),
                         charges=res["warm"]["mesh"]["charges"])
    json.dump(out, open(D + "topo/topo_pass_result.json", "w"), indent=1, ensure_ascii=False, default=list)
    for k in ("pass1T", "pass2T_warm", "pass2T_cold", "L1T_time_warm", "L1T_time_cold", "L3D_depth_warm", "L3D_depth_cold"):
        b = out[k]; print(k, {x: b[x] for x in ("iters", "period", "gates", "n_frustrated", "clusters", "top", "mesh", "sponge", "isolations")}, {x: b[x] for x in b if x.startswith(("rank", "gate_ch", "identical"))})
    for k in ("L1T_time", "L3D_depth"): o = out[k]; print(k, {x: o[x] for x in ("n_bonds", "displaced", "mean_disp", "max_disp", "loops_n", "loops_frustrated", "loop_classes", "fi_ub", "clusters_n", "clusters_sizes")})
    print("topo edges", [(e["a"], e["b"], e["km"]) for e in TE]); print("cells", out["cells"])
if __name__ == "__main__": main()
