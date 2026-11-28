#!/usr/bin/env python3
"""Oroboro concurrent sandbox on the public Peterson record (t118u). SPECULATIVE MODELING ONLY. No guilt/innocence conclusion.

One shared state S_t. Every tick, EVERY system reads S_t and writes its part of S_{t+1} (synchronous/Jacobi update; no system sees
another's tick-t+1 output). Her code is used unchanged where it exists:
  Genesis, Nexus, Transcriber, Dictator, LevyLedger, PrinciplesGate, make_env (Oasis 0.65 + homeostasis + damper)  <- metastasis_native/oro_native.py
  PolarityMesh / Edge / IonicOrigin (BFS charge from Genesis, lock vs frustrated, flip+re_stabilize)              <- metastasis_native/oro_mesh.py (from nacl_polarity_mesh.py)
  OroboroPipeline (Dictator->Transcriber->Levy->Nexus->RelationalSim parts->isolate most-drifted->recombine->damper) <- oroboro-relay/oroboro-core.js
  SpongeCompartment                                                                                              <- metastatic-cascade-analysis
  AdaptOrDie re-seat rule (fails>=2 on a frustrated seat -> re-seat on a locked edge)                             <- port of Part.step
  dream-catcher self-repairing niche (_adapt_niche melt window, repair 0.08 / rebuild 0.04, her U() hash)          <- port of oro_native._adapt_niche
Glue (labelled): variables/relations come from relations.py; Oasis features are mapped from mesh/Levy state; Levy event kinds are the
gate transitions of each tick (enter->detach, ->commit colonize, commit->buffer exit, ->recycle fail, steady clear).
"""
import sys, os, json, subprocess, importlib.util, random
import numpy as np
import networkx as nx
from networkx.algorithms.community import louvain_communities
R = "/workspace/oroboro-research/"; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, R + "metastasis_native")
from oro_native import PrinciplesGate, LevyLedger, Dictator, Transcriber, Genesis, Nexus, make_env, load_params, KINDS, U
from oro_mesh import PolarityMesh, Edge, IonicOrigin
import relations
spec = importlib.util.spec_from_file_location("mcm", "/workspace/github-staging/metastatic-cascade-analysis/metastatic_cascade_model.py")
mcm = importlib.util.module_from_spec(spec); spec.loader.exec_module(mcm)
CORE = "/workspace/gh-sync/oroboro-relay/oroboro-core.js"; DRIVER = R + "state_summary/peterson_pass/relay_driver.js"
P = load_params(R + "metastasis_native/params.json"); NAT = P["native"]
ALPHA, GAIN, LEVY_GAIN = NAT["damper_alpha"], NAT["damper_gain"], NAT["levy_gain"]; W_LEVY = P["levy_weights"]
NEUTRAL_W = 0.2; SUPPORT_W = 1.0
V0, R0, TAGS, DROPPED = relations.build()

def run(seed=0, start="cold_uniform", mesh_mode="full", niche=True, novelty="neutral", warm=None, subset=None, cap=500):
    rng = np.random.default_rng(seed)
    V = [v for v in V0 if (subset is None or v["id"] in subset)]
    order = list(rng.permutation(len(V))) if seed else list(range(len(V)))     # seed = presentation order (no forced order)
    V = [V[i] for i in order]; ids = [v["id"] for v in V]; idx = {k: i for i, k in enumerate(ids)}; M = len(ids)
    Rr = [r for r in R0 if r["a"] in idx and r["b"] in idx]
    if seed: Rr = [Rr[i] for i in rng.permutation(len(Rr))]
    pairs = {}
    for r in Rr: pairs.setdefault(tuple(sorted((r["a"], r["b"]), key=lambda x: idx[x])), []).append(r)
    A = np.zeros((M, M)); deg = np.zeros(M); opp = np.zeros(M)
    for (a, b), rs in pairs.items():
        ia, ib = idx[a], idx[b]; ty = [r["type"] for r in rs]; deg[ia] += 1; deg[ib] += 1
        wgt = SUPPORT_W * ("stated_support" in ty) + NEUTRAL_W * sum(t not in ("stated_support", "stated_contradict") for t in ty)
        if wgt > 0: A[ia, ib] = A[ib, ia] = min(1.0, wgt)
        if "stated_contradict" in ty: opp[ia] += 1; opp[ib] += 1
    nsrc = np.array([len(set(v["src"])) for v in V], float)
    nov = np.full(M, 0.5)
    if novelty == "chrono":
        from datetime import datetime
        mt = np.array([datetime.fromisoformat(v["origin"]).timestamp() for v in V]); nov = np.lexsort((np.arange(M), mt)).argsort() / max(1, M - 1)
    # ---------- NaCl polarity mesh (her BFS charge rule from Genesis) ----------
    mnodes = ["GENESIS"] + ids; medges = []; mown = []          # mown: pair key and role ('agree' half-edge or 'contradict')
    for (a, b), rs in pairs.items():
        ty = {r["type"] for r in rs}
        agree = ("stated_support" in ty) if mesh_mode == "polar" else bool(ty - {"stated_contradict"})
        if agree:
            m = f"m:{a}~{b}"; mnodes.append(m); medges += [Edge(a, m, kind="agree"), Edge(m, b, kind="agree")]; mown += [((a, b), "agree")] * 2
        if "stated_contradict" in ty: medges.append(Edge(a, b, kind="contradict")); mown.append(((a, b), "contradict"))
    par = {x: x for x in ids}
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for (a, b), rs in pairs.items():
        ty = {r["type"] for r in rs}
        if (mesh_mode == "full" and ty) or ("stated_support" in ty or "stated_contradict" in ty): par[f(a)] = f(b)
    comps = {}
    for x in ids: comps.setdefault(f(x), []).append(x)
    for c in comps.values():
        hub = max(c, key=lambda x: (deg[idx[x]], -idx[x])); g = f"g:{hub}"; mnodes.append(g)
        medges += [Edge("GENESIS", g, kind="genesis"), Edge(g, hub, kind="genesis")]; mown += [(None, "genesis")] * 2
    mesh = PolarityMesh(mnodes, medges, IonicOrigin()); mesh.assign_charges_from("GENESIS", +1); mesh.process_polarities()
    frustrated_at_build = [k for k, e in enumerate(mesh.edges) if not e.locked]
    node_edges = {i: [] for i in range(M)}
    for k, (key, role) in enumerate(mown):
        if key: node_edges[idx[key[0]]].append(k); node_edges[idx[key[1]]].append(k)
    def mesh_view():
        lf = np.ones(M); fr = np.zeros(M, bool)
        for i in range(M):
            ks = node_edges[i]
            if ks: lk = [mesh.edges[k].locked for k in ks]; lf[i] = sum(lk) / len(lk); fr[i] = not all(lk)
        fl = sum(1 for k, (key, _) in enumerate(mown) if key and not mesh.edges[k].locked) / max(1, sum(1 for key, _ in mown if key))
        return lf, fr, fl
    # ---------- systems ----------
    genesis = Genesis(); nexus = Nexus(); pg = PrinciplesGate(); tr = Transcriber(); dic = Dictator(tr); ledger = LevyLedger(W_LEVY)
    for i, v in enumerate(V): nexus.register(v["id"], dict(src=v["src"], mirror=genesis.mirror("peterson_sandbox", i)))
    relay = subprocess.Popen(["node", DRIVER, CORE, str(M)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    def relay_tick(msg): relay.stdin.write(json.dumps(msg) + "\n"); relay.stdin.flush(); return json.loads(relay.stdout.readline())
    random.seed(seed)
    # ---------- shared state S_0 ----------
    if start == "cold_uniform": w = np.full(M, 1.0 / M)
    elif start == "cold_random": w = rng.dirichlet(np.ones(M))
    gate = np.full(M, -1); labels = list(ids); pressure = 0.0; n_prev = 0; iso = None; ema = None
    fails = np.zeros(M, int); adapted = np.zeros(M, bool); prev_gate = np.full(M, -1)
    if start == "warm" and warm:
        w = np.array([warm["w"].get(i, 1.0 / M) for i in ids]); w /= w.sum(); gate = np.array([warm["gate"].get(i, -1) for i in ids])
        labels = [warm["labels"].get(i, i) if warm["labels"].get(i, i) in idx or warm["labels"].get(i) == "_recycled" else i for i in ids]
        pressure = warm["pressure"]; n_prev = int((gate == 2).sum())
    nexus.register("state", dict(n_active=n_prev, pressure=pressure, frust_level=mesh_view()[2], principles=True))
    hist = []; trace = []; status = f"iteration cap ({cap})"; period = None; fired = {k: 0 for k in
        ["genesis_mirror", "nexus_register", "nexus_telemeter", "oasis_commit", "oasis_buffer", "oasis_recycle", "pg_clamp", "pg_reroute", "pg_veto",
         "dictator_entries", "transcriber_critical", "levy_pulse_nonzero", "mesh_frustrated", "mesh_inversion_ok", "delta_isolate", "damper_pressure_up",
         "homeostasis_rest_bump", "sponge_absorb", "adapt_or_die", "niche_repair", "niche_rebuild", "relay_incoherent"]}
    for t in range(1, cap + 1):
        lf, fr, fl = mesh_view(); lf_eff = np.where(adapted, 1.0, lf)
        adm = gate != 0
        # Oasis (her make_env: 0.65 threshold + homeostasis rest bump + damper pressure), PrinciplesGate on its score
        env = make_env((n_prev, n_prev * 0.5e6), P, {"valuation_threshold": None}, pressure=pressure, damper_on=True, nexus_state=dict(principles=True, frust_level=fl))
        ten = np.minimum(1.0, opp / (1 + deg) + (1 - lf_eff)); coh = 0.5 * np.minimum(1.0, nsrc / 3.0) + 0.5 * lf_eff; res = w / w.max()
        raw = env["w"] @ np.vstack([nov, ten, coh, res]); sc = pg.apply_score(raw, env)
        fired["pg_clamp"] += int((raw > 0.99).sum()); fired["pg_reroute"] += int(fl > 0.6)
        thr = env["thr"]; g_new = np.where(sc >= thr, 2, np.where(sc >= 0.5 * thr, 1, 0)); g2 = pg.veto(g_new, env); fired["pg_veto"] += int(((g_new == 2) & (g2 == 1)).sum()); g_new = g2
        fired["homeostasis_rest_bump"] += int(env["rest"])
        # Dictator -> Transcriber -> Levy on the tick-t transitions (S_t only)
        counts = {k: 0 for k in KINDS}
        for i in range(M):
            a, b = prev_gate[i], gate[i]
            k = "detach" if a == -1 and b >= 0 else "colonize" if (b == 2 and a != 2) else "exit" if (a == 2 and b == 1) else "fail" if (b == 0 and a > 0) else ("clear" if b > 0 else None)
            if k: counts[k] += 1
        ents = dic.stream(t, counts); pulse = ledger.assess(ents); fired["dictator_entries"] += len(ents); fired["levy_pulse_nonzero"] += int(pulse > 0)
        e0 = ema if ema is not None else pulse; levy_spike = max(0.0, (pulse - e0) / e0) if e0 > 0 else 0.0; ema_new = (1 - ALPHA) * e0 + ALPHA * pulse
        # Sponge (her SpongeCompartment; deterministic membrane) holds the tick-t buffer
        sp = mcm.SpongeCompartment(capacity=50.0, permeability=0.0, membrane_gate=1.0, hard_cap=100.0)
        for i in np.where(gate == 1)[0]: sp.absorb(mcm.Cell(state="circulating", organ=ids[i]))
        fired["sponge_absorb"] += len(sp.contents)
        # Levy weight propagation over the relation graph (isolated part cut off by last tick's delta reconciliation)
        gf = np.array([{2: 1.0, 1: 0.5, 0: 0.1, -1: 0.5}[int(x)] for x in gate]); base = gf / gf.max()
        Ai = A.copy()
        if iso is not None:
            mb = np.array([labels[i] == iso for i in range(M)]); Ai[np.ix_(mb, ~mb)] = 0; Ai[np.ix_(~mb, mb)] = 0
        rs = Ai.sum(1, keepdims=True); An = np.where(rs > 0, Ai / np.maximum(rs, 1e-12), 0)
        w_new = 0.5 * base + 0.5 * (An @ (w / w.max())); w_new /= w_new.sum()
        # Nexus recombine (glue): Louvain communities on the relation graph of admitted variables, edge weight = relation strength x mean
        # Levy weight; the part isolated by last tick's delta reconciliation is cut off before recombining. Seeded = sensitivity.
        Gx = nx.Graph(); Gx.add_nodes_from(i for i in range(M) if adm[i])
        for i in range(M):
            if not adm[i]: continue
            for j in np.where(Ai[i] > 0)[0]:
                if j > i and adm[j]: Gx.add_edge(i, int(j), weight=float(Ai[i, j] * 0.5 * (w[i] + w[j]) * M))
        comms = louvain_communities(Gx, weight="weight", resolution=1.0, seed=seed) if Gx.number_of_nodes() else []
        lab = list(ids)
        for c in comms:
            hub = ids[max(c, key=lambda i: (w[i], -i))]
            for i in c: lab[i] = hub
        # AdaptOrDie (her rule): recycled at a frustrated seat twice running -> re-seat on its locked edges; joins the locked neighbour's niche
        fails_new = np.where((gate == 0) & fr & ~adapted, np.minimum(100, fails + 1), np.where(gate == 0, fails, 0))
        ad = np.where((fails_new >= 2) & fr & ~adapted)[0]; adapted_new = adapted.copy(); adapted_new[ad] = True; fails_new[ad] = 0; fired["adapt_or_die"] += len(ad)
        for i in range(M):
            if not adm[i]: lab[i] = "_recycled"
        for i in ad:
            lk = [k for k in node_edges[i] if mesh.edges[k].locked]
            nbrs = set()
            for k in lk:
                key = mown[k][0]; o = key[1] if key[0] == ids[i] else key[0]; nbrs.add(o)
            cand = [labels[idx[o]] for o in nbrs if labels[idx[o]] != "_recycled"]
            if cand: lab[i] = max(set(cand), key=lambda c: (cand.count(c), c))
        # Relay: RelationalSim parts vs Nexus whole -> delta -> isolate most-drifted part -> recombine (her oroboro-core.js)
        cl = sorted(set(l for l in labels if l != "_recycled"))
        whole = {c: int(round(1e5 * sum(w[i] for i in range(M) if labels[i] == c))) for c in cl}; local = {}
        for c in cl:
            mb = np.array([labels[i] == c for i in range(M)]); Am = A * np.outer(mb, mb); r_ = Am.sum(1, keepdims=True)
            Amn = np.where(r_ > 0, Am / np.maximum(r_, 1e-12), 0); wl = 0.5 * base + 0.5 * (Amn @ (w / w.max())); wl = wl / (0.5 * base + 0.5 * (An @ (w / w.max()))).sum()
            local[c] = {"flights": int(round(1e5 * wl[mb].sum())), "status": "ok"}
        out = relay_tick({"register": {c: {"flights": whole[c], "status": "ok"} for c in cl}, "radio": [V[i]["text"] for i in range(M) if gate[i] > 0], "local": local})
        fired["delta_isolate"] += int(out["isolated"] is not None); fired["relay_incoherent"] += int(not out["coherent"]); fired["transcriber_critical"] += sum(out["critical"])
        # dream-catcher self-repairing niche (her melt window / repair / rebuild), heat from tick-t transitions per niche
        rep_ev = []
        if niche:
            heat = {}; n_cleared = int(((gate == 0) & (prev_gate > 0)).sum())
            for i in range(M):
                if labels[i] == "_recycled": continue
                if (gate[i] == 2 and prev_gate[i] != 2) or (gate[i] == 0 and prev_gate[i] > 0) or (gate[i] == 1 and prev_gate[i] == 2): heat[labels[i]] = heat.get(labels[i], 0) + 1
            for o, c in enumerate(cl):
                h = heat.get(c, 0) / (1.0 + heat.get(c, 0)); memb = {ids[i] for i in range(M) if labels[i] == c}
                if NAT["melt_lo"] <= h <= NAT["melt_hi"]:
                    u = float(U(seed, np.array([1000 + o], dtype=np.uint64), t, 70)[0])
                    if u < NAT["repair_rate"]:
                        cands = [k for k, (key, _) in enumerate(mown) if key and (key[0] in memb or key[1] in memb) and not mesh.edges[k].locked and not mesh.edges[k].repaired]
                        if cands: rep_ev.append(("repair", cands[int(u * 1e6) % len(cands)]))
                if n_cleared > 0:
                    u2 = float(U(seed, np.array([2000 + o], dtype=np.uint64), t, 71)[0])
                    if u2 < NAT["rebuild_rate"]:
                        cands = [k for k, (key, _) in enumerate(mown) if key and (key[0] in memb or key[1] in memb) and mesh.edges[k].repaired]
                        if cands: rep_ev.append(("rebuild", cands[int(u2 * 1e6) % len(cands)]))
        # damper / homeostasis (S_t load and Levy spike)
        n_now = int((gate == 2).sum()); spike = max(0.0, (n_now - P["homeostasis"]["rest_load"]) / P["homeostasis"]["rest_load"])
        p_new = (1 - ALPHA) * pressure + ALPHA * GAIN * (spike + LEVY_GAIN * levy_spike); fired["damper_pressure_up"] += int(p_new > pressure + 1e-12)
        # Genesis + Nexus register/telemeter (S_t)
        nexus.register("state", dict(n_active=n_now, levy_pulse=pulse, frust_level=fl, pressure=p_new, principles=True, genesis_closed=all(k in nexus.registry for k in ids)))
        nexus.telemeter(t, dict(n_active=n_now, sum_epi_int=int(1e6 * float(w_new.sum())))); fired["nexus_register"] += 1; fired["nexus_telemeter"] += 1
        fired["genesis_mirror"] += int(nexus.registry["state"]["genesis_closed"])
        # ---- synchronous commit of S_{t+1} ----
        for kind_, k in rep_ev:
            mesh.edges[k].repaired = (kind_ == "repair"); fired["niche_" + kind_] += 1
        if rep_ev: mesh.process_polarities()
        inv_ok = mesh.inversion_holds(); fired["mesh_inversion_ok"] += int(inv_ok); fired["mesh_frustrated"] += int(fl > 0)
        fired["oasis_commit"] += int((g_new == 2).sum()); fired["oasis_buffer"] += int((g_new == 1).sum()); fired["oasis_recycle"] += int((g_new == 0).sum())
        dw = float(np.abs(w_new - w).max()); dp = abs(p_new - pressure)
        same = (gate == g_new).all() and labels == lab and not rep_ev and not len(ad)
        prev_gate, gate, w, labels, pressure, n_prev, iso, ema, fails, adapted = gate, g_new, w_new, lab, p_new, n_now, out["isolated"], ema_new, fails_new, adapted_new
        rep_state = tuple(sorted(k for k, e in enumerate(mesh.edges) if e.repaired))
        hist.append(dict(t=t, thr=float(thr), H=float(env["H"]), commit=int((gate == 2).sum()), buffer=int((gate == 1).sum()), recycle=int((gate == 0).sum()),
                         pulse=float(pulse), pressure=float(pressure), isolated=iso, n_clusters=len(set(l for l in labels if l != "_recycled")), frust_level=fl,
                         repaired=len(rep_state), adapted=int(adapted.sum()), inversion_holds=bool(inv_ok), dw=dw))
        trace.append((gate.copy(), w.copy(), list(labels), pressure, rep_state, adapted.copy(), (prev_gate == gate).all()))
        if t > 3 and same and dw < 1e-9 and dp < 1e-9: status = "fixed point"; period = 1; break
        for pp in range(2, 41):
            if len(trace) >= 2 * pp + 1 and all((trace[-1 - j][0] == trace[-1 - j - pp][0]).all() and trace[-1 - j][2] == trace[-1 - j - pp][2] and trace[-1 - j][4] == trace[-1 - j - pp][4]
                                               and (trace[-1 - j][5] == trace[-1 - j - pp][5]).all() and np.abs(trace[-1 - j][1] - trace[-1 - j - pp][1]).max() < 1e-6 for j in range(pp + 1)):
                status = f"limit cycle, period {pp}"; period = pp; break
        if period: break
    relay.stdin.close(); relay.wait()
    L = period or 10                                                   # observation window = one full cycle (or last 10 ticks at the cap)
    win = trace[-L:]
    gate_set = {ids[i]: sorted({int(s[0][i]) for s in win}) for i in range(M)}
    lab_set = {ids[i]: sorted({s[2][i] for s in win}) for i in range(M)}
    rel_state = {}
    for k, (key, role) in enumerate(mown):
        if not key: continue
        kk = "~".join(sorted(key))
        d = rel_state.setdefault(kk + "|" + role, dict(locked=True, repaired=False, frustrated_at_build=False))
        d["locked"] &= bool(mesh.edges[k].locked); d["repaired"] |= bool(mesh.edges[k].repaired); d["frustrated_at_build"] |= (k in frustrated_at_build)
    return dict(seed=seed, start=start, mesh_mode=mesh_mode, niche=niche, novelty=novelty, n_vars=M, n_pairs=len(pairs), n_relations=len(Rr),
                ticks=t, status=status, period=period, history=hist, fired=fired, gate_set=gate_set, label_set=lab_set,
                final=dict(w={ids[i]: float(w[i]) for i in range(M)}, gate={ids[i]: int(gate[i]) for i in range(M)}, labels={ids[i]: labels[i] for i in range(M)}, pressure=float(pressure)),
                adapted=[ids[i] for i in range(M) if adapted[i]], rel_state=rel_state, charges={k: int(v) for k, v in mesh.charge.items() if k in idx},
                mesh=dict(nodes=len(mesh.nodes), edges=len(mesh.edges), components=len(comps), inversion_holds_final=bool(mesh.inversion_holds())),
                levy=dict(total=ledger.total_weight), transcriber=dict(chronicles=len(tr.chronicles), anonymous_log=len(tr.anonymous_log)),
                nexus=dict(registered=len(nexus.registry), archive=len(nexus.archive)))

if __name__ == "__main__":
    import time; t0 = time.time(); r = run(0); print(time.time() - t0, r["ticks"], r["status"], r["fired"], r["history"][-1])
