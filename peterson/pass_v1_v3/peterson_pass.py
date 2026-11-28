#!/usr/bin/env python3
"""Peterson structural pass (t104u-t108u). SPECULATIVE STRUCTURAL MAPPING ONLY. No verdict.

Adapted from combined_report/integrated_pass/integrated_pass.py. Runs Caitlyn Randels' own component code, unchanged,
as ONE loop per iteration over ALL claim nodes at once, iterating to convergence:
 Genesis seed -> Nexus register -> Oasis score (her weights/threshold via make_env) -> PrinciplesGate.apply_score/veto
 -> NaCl PolarityMesh consensus (signed edges, Genesis anchors) -> native Dictator.stream -> Transcriber -> LevyLedger.assess
 (+ relay Dictator/Transcriber/Levy via OroboroPipeline) -> Levy salience -> Sponge (buffered claims) -> delta reconciliation
 (relay isolate/recombine; contradictions flagged, NOT resolved) -> damper -> homeostasis -> next iteration.
Differences from the t93u pass (all labelled glue): nodes/edges are claims from public sources; no 'supersede' edges; no edge is
marked repaired (so frustrated edges stay frustrated); nothing here is evidentiary weighting.
"""
import sys, os, re, json, subprocess, importlib.util, random
import numpy as np
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__)); R = "/workspace/oroboro-research/"
sys.path.insert(0, HERE); sys.path.insert(0, R + "metastasis_native")
import nodes_p, edges_p, overlay_p
from oro_native import (PrinciplesGate, LevyLedger, Dictator, Transcriber, Genesis, Nexus, make_env, load_params, KINDS)
from oro_mesh import PolarityMesh, Edge, IonicOrigin
spec = importlib.util.spec_from_file_location("mcm", "/workspace/github-staging/metastatic-cascade-analysis/metastatic_cascade_model.py")
mcm = importlib.util.module_from_spec(spec); spec.loader.exec_module(mcm)      # SpongeCompartment (her class)
CORE = "/tmp/verify_oroboro-relay/oroboro-core.js"
P = load_params(R + "metastasis_native/params.json"); NAT = P["native"]
ALPHA, GAIN, LEVY_GAIN = NAT["damper_alpha"], NAT["damper_gain"], NAT["levy_gain"]; W_LEVY = P["levy_weights"]
SECONDARY_SRC = {nodes_p.PWC, nodes_p.FREYTR, nodes_p.E195D, nodes_p.PET15, nodes_p.APPEAL}
ROLE_KIND = dict(record="colonize", challenge="detach", disposition="clear", party="clear", open="extract", context="clear")

def run(variant="A", drop_secondary=False, overlay=False, warm=None, lattice=None, extra=None):
    N = [dict(n) for n in nodes_p.N]; E = [dict(e) for e in edges_p.E]
    if overlay: N += [dict(n) for n in overlay_p.N]; E += [dict(e) for e in overlay_p.E]
    if extra: E += [dict(e) for e in extra]             # topo pass: neutral DEM-derived co-location edges (colocated_topo)
    if lattice: E += [dict(e) for e in lattice]          # pass 3: 3-D rock-salt lattice bonds (opposite charge required)      # pass 2: overlay anchors + neutral co-location edges
    if drop_secondary:
        keep = [n for n in N if not set(n["src"]) <= SECONDARY_SRC or not n["src"]]
        ks = {n["id"] for n in keep}; N = keep; E = [e for e in E if e["a"] in ks and e["b"] in ks]
    ids = [n["id"] for n in N]; idx = {k: i for i, k in enumerate(ids)}; M = len(ids)
    kind = [ROLE_KIND[n["role"]] if variant == "B" else "clear" for n in N]          # A/C: flat Levy kind; B: role-based
    corr = np.array([len(set(n["src"])) for n in N], float)                          # distinct public source URLs listed for the node
    mt = np.array([datetime.fromisoformat(n["origin"]).timestamp() for n in N], float)
    rank = np.lexsort((np.arange(M), mt)).argsort(); nov = rank / max(1, M - 1)       # chronological entry into the record
    if variant == "C": nov = np.full(M, 0.5)                                         # recency removed (Oasis 'novelty' != legal 'new')
    AGREE = {"support": 1.0, "same_lever": 0.4, "provenance": 0.4, "colocated_space": 0.4, "colocated_time": 0.4, "lattice": 0.4, "colocated_topo": 0.4}   # Levy-graph weights; only support/contradict carry mesh polarity
    POLAR_AGREE = {"support"}
    A = np.zeros((M, M)); deg = np.zeros(M); opp_deg = np.zeros(M)
    for e in E:
        a, b = idx[e["a"]], idx[e["b"]]; deg[a] += 1; deg[b] += 1
        if e["type"] in AGREE: A[a, b] = A[b, a] = max(A[a, b], AGREE[e["type"]])
        else: opp_deg[a] += 1; opp_deg[b] += 1
    def build_mesh():
        nodes = ["GENESIS"] + ids; medges = []; owner = []
        for k, e in enumerate(E):
            if e["type"] in POLAR_AGREE:
                m = f"m{k}"; nodes.append(m); medges += [Edge(e["a"], m, kind="agree"), Edge(m, e["b"], kind="agree")]; owner += [k, k]
            elif e["type"] in ("contradict", "lattice"):
                ed = Edge(e["a"], e["b"], kind=e["type"]); ed.repaired = False; medges.append(ed); owner.append(k)
        par = {x: x for x in ids}
        def f(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for e in E:
            if e["type"] in ("support", "contradict", "lattice"): par[f(e["a"])] = f(e["b"])
        comps = {}
        for x in ids: comps.setdefault(f(x), []).append(x)
        for c in comps.values():
            hub = max(c, key=lambda x: (deg[idx[x]], x)); nodes.append(f"g_{hub}")
            medges += [Edge("GENESIS", f"g_{hub}", kind="genesis"), Edge(f"g_{hub}", hub, kind="genesis")]; owner += [-1, -1]
        mesh = PolarityMesh(nodes, medges, IonicOrigin()); mesh.assign_charges_from("GENESIS", +1); mesh.process_polarities()
        return mesh, owner, len(comps)
    mesh, owner, n_comp = build_mesh()
    locked_by_edge = {}
    for ed, k in zip(mesh.edges, owner):
        if k >= 0: locked_by_edge[k] = locked_by_edge.get(k, True) and ed.locked
    lock = np.zeros(M); tot = np.zeros(M); frustrated = []
    for k, ok in locked_by_edge.items():
        for x in (E[k]["a"], E[k]["b"]): tot[idx[x]] += 1; lock[idx[x]] += ok
        if not ok: frustrated.append(k)
    lock_frac = np.where(tot > 0, lock / np.maximum(tot, 1), 1.0); inversion = mesh.inversion_holds()
    frust_level = len(frustrated) / max(1, len(E))
    ten = np.minimum(1.0, opp_deg / (1 + deg) + (1 - lock_frac)); coh = 0.5 * np.minimum(1.0, corr / 3.0) + 0.5 * lock_frac
    contradictions = [(e["a"], e["b"], e["note"]) for e in E if e["type"] == "contradict"]
    bridges = {}
    for a, b, _ in contradictions:
        bridges[(a, b)] = [ids[k] for k in range(M) if A[k, idx[a]] >= 1.0 and A[k, idx[b]] >= 1.0]   # info only; nothing is 'resolved'
    relay = subprocess.Popen(["node", os.path.join(HERE, "relay_driver.js"), CORE, str(M)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    def relay_tick(msg):
        relay.stdin.write(json.dumps(msg) + "\n"); relay.stdin.flush(); return json.loads(relay.stdout.readline())
    genesis = Genesis(); nexus = Nexus(); pg = PrinciplesGate(); transcriber = Transcriber(); dictator = Dictator(transcriber); ledger = LevyLedger(W_LEVY)
    for i, nd in enumerate(N): nexus.register(nd["id"], dict(role=nd["role"], src=nd["src"], mirror=genesis.mirror("claims", i)))
    nexus.register("state", dict(n_active=0, levy_pulse=0.0, frust_level=frust_level, pressure=0.0, principles=True, genesis_closed=True))
    gate = np.full(M, -1); w = np.array([W_LEVY[k] for k in kind], float)
    if warm:        # feed pass-1 final Levy weights back in as the starting state (new overlay nodes start at the pass-1 mean)
        mean = float(np.mean(list(warm.values()))); w = np.array([warm.get(i, mean) for i in ids], float)
    w /= w.sum(); labels = list(ids)
    pressure = 0.0; n_prev = 0; iso = None; hist = []; vetoes_total = 0; sponge_hist = []; mod_total = 0
    trace = []; status = 'iteration cap (500)'; period = None
    for it in range(1, 501):
        env = make_env((n_prev, n_prev * 0.5e6), P, {"valuation_threshold": None}, pressure=pressure, damper_on=True, nexus_state=nexus.registry["state"])
        res_f = w / w.max()
        raw = env["w"] @ np.vstack([nov, ten, coh, res_f]); score = pg.apply_score(raw, env); mod_total += int((np.abs(score - raw) > 1e-12).sum())
        thr = env["thr"]; g = np.where(score >= thr, 2, np.where(score >= 0.5 * thr, 1, 0))
        g2 = pg.veto(g, env); vetoes = int(((g == 2) & (g2 == 1)).sum()); vetoes_total += vetoes; g = g2
        counts = {k: 0 for k in KINDS}
        for i in np.where(g > 0)[0]: counts[kind[i]] += 1
        entries = dictator.stream(it, counts); pulse = ledger.assess(entries)
        ema = ledger.ema if ledger.ema is not None else pulse
        levy_spike = max(0.0, (pulse - ema) / ema) if ema > 0 else 0.0; ledger.ema = (1 - ALPHA) * ema + ALPHA * pulse
        sp = mcm.SpongeCompartment(capacity=50.0, permeability=0.0, membrane_gate=1.0, hard_cap=100.0)     # deterministic: absorbs every buffered claim
        for i in np.where(g == 1)[0]: sp.absorb(mcm.Cell(state="circulating", organ=ids[i]))
        sponge_hist.append((len(sp.contents), sp.fill_level()))
        gf = np.array([{2: 1.0, 1: 0.5, 0: 0.1}[int(x)] for x in g]); base = np.array([W_LEVY[k] for k in kind], float) * gf; base /= base.max()
        Aiso = A.copy()
        if iso is not None:
            memb = np.array([labels[i] == iso for i in range(M)]); Aiso[np.ix_(memb, ~memb)] = 0; Aiso[np.ix_(~memb, memb)] = 0
        rs = Aiso.sum(1, keepdims=True); An = np.where(rs > 0, Aiso / np.maximum(rs, 1e-12), 0)
        w_new = 0.5 * base + 0.5 * (An @ (w / w.max())); w_new = w_new / w_new.sum()
        adm = g > 0; new_labels = list(ids); order = sorted(range(M), key=lambda i: (-w_new[i], ids[i]))
        for _ in range(60):
            changed = False
            for i in order:
                if not adm[i]: continue
                sc = {new_labels[i]: w_new[i]}
                for j in np.where(A[i] > 0)[0]:
                    if adm[j]: sc[new_labels[j]] = sc.get(new_labels[j], 0) + A[i, j] * w_new[j]
                best = max(sc.items(), key=lambda kv: (kv[1], kv[0]))[0]
                if best != new_labels[i]: new_labels[i] = best; changed = True
            if not changed: break
        sizes = {}
        for i in range(M):
            if adm[i]: sizes[new_labels[i]] = sizes.get(new_labels[i], 0) + 1
        for i in range(M):
            if adm[i] and sizes[new_labels[i]] < 3:
                sc = {}
                for j in np.where(A[i] > 0)[0]:
                    if adm[j] and sizes[new_labels[j]] >= 3: sc[new_labels[j]] = sc.get(new_labels[j], 0) + A[i, j] * w_new[j]
                if sc: new_labels[i] = max(sc.items(), key=lambda kv: (kv[1], kv[0]))[0]
        for i in range(M):
            if not adm[i]: new_labels[i] = "_recycled"
        cl = sorted(set(l for l in new_labels if l != "_recycled"))
        whole = {c: int(round(1e5 * sum(w_new[i] for i in range(M) if new_labels[i] == c))) for c in cl}; local = {}
        for c in cl:
            memb = np.array([new_labels[i] == c for i in range(M)]); Ai = A * np.outer(memb, memb); r = Ai.sum(1, keepdims=True)
            Ain = np.where(r > 0, Ai / np.maximum(r, 1e-12), 0); wl = 0.5 * base + 0.5 * (Ain @ (w / w.max())); wl = wl / (0.5 * base + 0.5 * (An @ (w / w.max()))).sum()
            local[c] = {"flights": int(round(1e5 * wl[memb].sum())), "status": "ok"}
        out = relay_tick({"register": {c: {"flights": whole[c], "status": "ok"} for c in cl}, "radio": [N[i]["text"] for i in range(M) if adm[i]], "local": local})
        iso = out["isolated"]
        n_now = int((g == 2).sum()); spike = max(0.0, (n_now - P["homeostasis"]["rest_load"]) / P["homeostasis"]["rest_load"])
        p_new = (1 - ALPHA) * pressure + ALPHA * GAIN * (spike + LEVY_GAIN * levy_spike)
        nexus.register("state", dict(n_active=n_now, levy_pulse=pulse, frust_level=frust_level, pressure=p_new, principles=True, genesis_closed=all(k in nexus.registry for k in ids)))
        nexus.telemeter(it, dict(n_active=n_now, sum_epi_int=int(1e6 * float(w_new.sum()))))
        dw = float(np.abs(w_new - w).max()); dp = abs(p_new - pressure); same = (gate == g).all() and labels == new_labels
        hist.append(dict(it=it, thr=float(thr), H=float(env["H"]), committed=n_now, buffered=int((g == 1).sum()), recycled=int((g == 0).sum()), vetoes=vetoes,
                         pulse=float(pulse), pressure=float(p_new), relay_pressure=out["pressure"], relay_limit=out["limit"], relay_coherent=out["coherent"],
                         isolated=iso, n_clusters=len(cl), dw=dw, dp=float(dp)))
        gate, w, labels, pressure, n_prev = g, w_new, new_labels, p_new, n_now
        trace.append((g.copy(), w_new.copy(), list(new_labels), p_new))
        if it > 3 and same and dw < 1e-9 and dp < 1e-9: status = "fixed point (converged)"; period = 1; break
        for pp in range(2, 41):                    # limit-cycle detection: state repeats with period pp, twice over
            if len(trace) >= 2 * pp + 1 and all((trace[-1 - j][0] == trace[-1 - j - pp][0]).all() and trace[-1 - j][2] == trace[-1 - j - pp][2]
                                                  and np.abs(trace[-1 - j][1] - trace[-1 - j - pp][1]).max() < 1e-6 for j in range(pp + 1)):
                status = f"limit cycle, period {pp} (state repeats; weights within 1e-6)"; period = pp; break
        if period: break
    relay.stdin.close(); relay.wait()
    clusters = {}
    for i in range(M): clusters.setdefault(labels[i], []).append(i)
    tot_adm = sum(w[i] for i in range(M) if gate[i] > 0); cl_out = []
    for c, mem in clusters.items():
        if c == "_recycled": continue
        cl_out.append(dict(hub=ids[max(mem, key=lambda i: w[i])], share=float(sum(w[i] for i in mem) / tot_adm), members=[ids[i] for i in sorted(mem, key=lambda i: -w[i])]))
    cl_out.sort(key=lambda d: -d["share"])
    return dict(variant=variant, drop_secondary=drop_secondary, overlay=overlay, lattice=bool(lattice), warm_start=bool(warm), n_nodes=M, n_edges=len(E), iterations=it,
        converged=(period == 1), status=status, period=period, first_fixed_gate_iteration=next((h['it'] for h in hist if all((h2['committed'],h2['buffered'],h2['recycled'])==(h['committed'],h['buffered'],h['recycled']) for h2 in hist[h['it']-1:])), None), final_dw=hist[-1]["dw"], final_dp=hist[-1]["dp"],
        edge_types={t: sum(1 for e in E if e["type"] == t) for t in sorted(set(e["type"] for e in E))},
        mesh=dict(components_seeded_by_genesis=n_comp, mesh_nodes=len(mesh.nodes), mesh_edges=len(mesh.edges), inversion_holds=bool(inversion),
                  frustrated=[dict(a=E[k]["a"], b=E[k]["b"], type=E[k]["type"], basis=E[k]["note"]) for k in frustrated], frust_level=frust_level, charges={k: int(v) for k, v in mesh.charge.items() if k in idx}, edge_lock=[dict(a=E[k]['a'], b=E[k]['b'], type=E[k]['type'], locked=bool(v)) for k, v in sorted(locked_by_edge.items())]),
        delta_reconciliation=dict(contradictions=[dict(a=a, b=b, basis=nt, bridging_nodes=bridges[(a, b)]) for a, b, nt in contradictions],
                                  resolved_count=0, note="no contradiction is marked resolved; bridging nodes are listed for information only"),
        principles_gate=dict(score_modifications_total=mod_total, vetoes_total=vetoes_total, final_H=hist[-1]["H"],
                             adapt_or_die="not applicable (acts on cells that fail repeatedly at a niche; no analogue for claims)"),
        sponge=dict(final_held=sponge_hist[-1][0], final_fill=sponge_hist[-1][1], max_held=max(h[0] for h in sponge_hist)),
        levy=dict(total_weight=ledger.total_weight, ema=ledger.ema),
        transcriber=dict(chronicles=len(transcriber.chronicles), anonymous_log=len(transcriber.anonymous_log), sample=[c["text"] for c in transcriber.chronicles[:3]] + [c["text"] for c in transcriber.chronicles[-2:]]),
        nexus=dict(registered=len(nexus.registry), archived_telemetry=len(nexus.archive), genesis_mirror_example=nexus.registry[ids[0]]["mirror"] | {"weight": "inf"}),
        relay=dict(isolations=sum(1 for h in hist if h["isolated"]), last=hist[-1]),
        clusters=cl_out, history=hist,
        nodes=[dict(id=ids[i], domain=N[i]["domain"], role=N[i]["role"], levy_kind=kind[i], gate={2: "commit", 1: "buffer", 0: "recycle"}[int(gate[i])], levy_w=float(w[i]),
                    nov=float(nov[i]), ten=float(ten[i]), coh=float(coh[i]), n_sources=int(corr[i]), lock_frac=float(lock_frac[i]), cluster=labels[i]) for i in range(M)])

def summarize(runs):
    for k, r in runs.items():
        g = {x: sum(1 for n in r["nodes"] if n["gate"] == x) for x in ("commit", "buffer", "recycle")}
        print(k, "nodes", r["n_nodes"], "edges", r["n_edges"], "iters", r["iterations"], r["status"], "gates", g, "frustrated", [(f["a"], f["b"], f["type"]) for f in r["mesh"]["frustrated"]],
              "pg mods", r["principles_gate"]["score_modifications_total"], "vetoes", r["principles_gate"]["vetoes_total"], "sponge", r["sponge"], "clusters", len(r["clusters"]), "isolations", r["relay"]["isolations"])

if __name__ == "__main__":
    runs = {"A_primary": run("A"), "B_role_kinds": run("B"), "C_no_recency": run("C"), "D_primary_sources_only": run("A", drop_secondary=True)}
    json.dump(runs, open(os.path.join(HERE, "peterson_pass_result.json"), "w"), indent=1, ensure_ascii=False); summarize(runs)
    warm = {n["id"]: n["levy_w"] for n in runs["A_primary"]["nodes"]}
    r2 = {"P2_A_overlay_warm": run("A", overlay=True, warm=warm), "P2_A_overlay_cold": run("A", overlay=True), "P2_B_overlay": run("B", overlay=True), "P2_C_overlay": run("C", overlay=True)}
    json.dump(r2, open(os.path.join(HERE, "peterson_pass2_result.json"), "w"), indent=1, ensure_ascii=False); summarize(r2)
