import json, numpy as np, networkx as nx, sys, itertools
D = "/workspace/oroboro-research/state_summary/peterson_pass/"; sys.path.insert(0, D)
import mesh3d as M, peterson_pass as PP
R = json.load(open(D + "peterson_3d_result.json")); P1 = json.load(open(D + "peterson_pass_result.json"))["A_primary"]; P2 = json.load(open(D + "peterson_pass2_result.json"))["P2_A_overlay_warm"]
claim_ids = [n["id"] for n in M.NP.N]
def g3(r): return {k: sum(1 for n in r["nodes"] if n["gate"] == k) for k in ("commit", "buffer", "recycle")}
out = {}
def lattice_stats(name):
    pos = {k: tuple(v) for k, v in R[name]["pos"].items()}; occ = {v: k for k, v in pos.items()}
    claim_pairs = {}
    for e in M.PP.edges_p.E + M.PP.overlay_p.E: claim_pairs.setdefault(frozenset((e["a"], e["b"])), []).append(e["type"])
    # unit-square plaquettes fully occupied
    pl = 0
    for s in occ:
        for ax1, ax2 in ((0, 1), (0, 2), (1, 2)):
            a = list(s); b = list(s); c = list(s); b[ax1] += 1; c[ax2] += 1; d = list(b); d[ax2] += 1
            if all(tuple(t) in occ for t in (a, b, c, d)): pl += 1
    bonds = R[name]["lattice_edges"]; rel = {}
    for e in bonds:
        t = tuple(sorted(set(claim_pairs.get(frozenset((e["a"], e["b"])), ["none"])))); rel[t] = rel.get(t, 0) + 1
    ch = R[name + "_warm"]["result"]["mesh"]["charges"]
    fr = [f for f in R[name + "_warm"]["result"]["mesh"]["frustrated"]]
    frt = {}
    for f in fr: frt[f["type"]] = frt.get(f["type"], 0) + 1
    loops = R[name]["loops"]; cls = {"pure_lattice": [0, 0], "pure_claim": [0, 0], "mixed": [0, 0]}
    for l in loops:
        k = set(l["kinds"]); c = "pure_lattice" if k == {"lattice"} else "pure_claim" if "lattice" not in k else "mixed"
        cls[c][0] += 1; cls[c][1] += int(l["frustrated"])
    # claim-edge geometry
    geo = {}
    for e in M.PP.edges_p.E:
        if e["type"] not in ("support", "contradict", "same_lever", "provenance"): continue
        a, b = pos[e["a"]], pos[e["b"]]; d = [abs(x - y) for x, y in zip(a, b)]
        g = geo.setdefault(e["type"], dict(n=0, same_column=0, same_layer=0, adjacent=0, mean_manhattan=0.0)); g["n"] += 1
        g["same_column"] += int(d[0] == 0 and d[1] == 0 and d[2] > 0); g["same_layer"] += int(d[2] == 0); g["adjacent"] += int(sum(d) == 1); g["mean_manhattan"] += sum(d)
    for g in geo.values(): g["mean_manhattan"] = round(g["mean_manhattan"] / g["n"], 2)
    return dict(n_sites=len(occ), n_bonds=len(bonds), occupied_unit_plaquettes=pl, bond_relation=[dict(rel=list(k), n=v) for k, v in sorted(rel.items(), key=lambda kv: -kv[1])],
                frustrated_by_type=frt, frustrated_edges=fr, loop_classes={k: dict(n=v[0], frustrated=v[1]) for k, v in cls.items()}, claim_edge_geometry=geo,
                fi_ub=R[name]["frustration_index_ub"], mean_disp=float(np.mean(list(R[name]["displacement"].values()))), max_disp=int(max(R[name]["displacement"].values())), displaced=sum(1 for v in R[name]["displacement"].values() if v > 0))
for nm in ("L1_parity_matched", "L2_natural"): out[nm] = lattice_stats(nm)
# consensus clusters (components of locked polar edges among claim+anchor nodes)
allids = claim_ids + [n["id"] for n in M.OV.N]
def cc(r, ids): return M.consensus_clusters(r["mesh"]["edge_lock"], ids)
def describe(comps): return dict(n=len(comps), sizes=[len(c) for c in comps[:8]], singletons=sum(1 for c in comps if len(c) == 1), largest_members=comps[0][:14])
out["consensus"] = {"pass1": describe(cc(P1, claim_ids)), "pass2": describe(cc(P2, allids)), "L1": describe(cc(R["L1_parity_matched_warm"]["result"], allids)), "L2": describe(cc(R["L2_natural_warm"]["result"], allids))}
# pass-3 vs pass-2 comparisons
def cmp(name):
    r = R[name]["result"]; a = {n["id"]: n for n in P2["nodes"]}; b = {n["id"]: n for n in r["nodes"]}; ids = list(a)
    s1 = sum(a[i]["levy_w"] for i in ids); s2 = sum(b[i]["levy_w"] for i in ids)
    r1 = {i: k for k, i in enumerate(sorted(ids, key=lambda i: -a[i]["levy_w"]))}; r2 = {i: k for k, i in enumerate(sorted(ids, key=lambda i: -b[i]["levy_w"]))}
    mov = sorted(((i, a[i]["levy_w"] / s1, b[i]["levy_w"] / s2) for i in ids), key=lambda t: -abs(t[2] / t[1] - 1))[:6]
    f2 = {(f["a"], f["b"]) for f in P2["mesh"]["frustrated"]}; f3 = {(f["a"], f["b"]) for f in r["mesh"]["frustrated"]}
    return dict(iters=r["iterations"], status=r["status"].split(" (")[0], period=r["period"], gates=g3(r), gate_changes=[(i, a[i]["gate"], b[i]["gate"]) for i in ids if a[i]["gate"] != b[i]["gate"]],
                rank_corr=float(np.corrcoef([r1[i] for i in ids], [r2[i] for i in ids])[0, 1]), movers=[(i, round(x, 4), round(y, 4)) for i, x, y in mov],
                new_frustrated=sorted(f3 - f2), resolved_frustrated=sorted(f2 - f3), n_frustrated=len(f3), n_clusters=len(r["clusters"]), top_cluster=(r["clusters"][0]["hub"], round(r["clusters"][0]["share"], 3)),
                mesh=(r["mesh"]["mesh_nodes"], r["mesh"]["mesh_edges"], r["mesh"]["components_seeded_by_genesis"]), contradictions=len(r["delta_reconciliation"]["contradictions"]),
                pg=(r["principles_gate"]["score_modifications_total"], r["principles_gate"]["vetoes_total"]), sponge=r["sponge"]["final_held"], chron=r["transcriber"]["chronicles"], maxp=max(h["pressure"] for h in r["history"]),
                edge_types=r["edge_types"], pulse=r["history"][-1]["pulse"])
for nm in ("L1_parity_matched_warm", "L1_parity_matched_cold", "L2_natural_warm", "L2_natural_cold"): out[nm] = cmp(nm)
out["pass_refs"] = dict(p1=dict(iters=P1["iterations"], period=P1["period"], gates=g3(P1), nf=len(P1["mesh"]["frustrated"])), p2=dict(iters=P2["iterations"], period=P2["period"], gates=g3(P2), nf=len(P2["mesh"]["frustrated"])))
out["loops_ref"] = dict(p1=dict(n=len(R["pass1_loops"]), frustrated=sum(1 for l in R["pass1_loops"] if l["frustrated"]), fi=R["pass1_fi"]), p2=dict(n=len(R["pass2_loops"]), frustrated=sum(1 for l in R["pass2_loops"] if l["frustrated"]), fi=R["pass2_fi"]))
out["frustrated_loops"] = {nm: [dict(len=l["len"], nodes=l["nodes"], kinds=l["kinds"]) for l in R[nm]["loops"] if l["frustrated"]] for nm in ("L1_parity_matched",)}
out["frustrated_loops_pass1"] = [dict(len=l["len"], nodes=l["nodes"], kinds=l["kinds"]) for l in R["pass1_loops"] if l["frustrated"]]
json.dump(out, open(D + "peterson_3d_analysis.json", "w"), indent=1, default=str)
for k in ("L1_parity_matched", "L2_natural"):
    o = out[k]; print(k, {x: o[x] for x in ("n_sites", "n_bonds", "occupied_unit_plaquettes", "frustrated_by_type", "loop_classes", "fi_ub", "mean_disp", "max_disp", "displaced")}); print("  rel", o["bond_relation"][:6]); print("  geo", o["claim_edge_geometry"])
print(json.dumps(out["consensus"], indent=0)[:1500])
for nm in ("L1_parity_matched_warm", "L1_parity_matched_cold", "L2_natural_warm", "L2_natural_cold"): print(nm, {x: out[nm][x] for x in ("iters", "period", "gates", "rank_corr", "new_frustrated", "resolved_frustrated", "n_frustrated", "n_clusters", "top_cluster", "mesh", "gate_changes")})
print(out["frustrated_loops"], out["frustrated_loops_pass1"])
