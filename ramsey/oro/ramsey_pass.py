#!/usr/bin/env python3
"""Oroboro conjunctive pass over the public JonBenet Ramsey record (speculative modeling only).
Components are IMPORTED UNCHANGED from caitlynrandels-del repos (read-only clones):
  Oroboro/research/metastasis-native/oro_native.py  (PrinciplesGate, LevyLedger, Dictator, Transcriber, Genesis, Nexus, make_env)
  Oroboro/research/metastasis-native/oro_mesh.py    (PolarityMesh, Edge, IonicOrigin)
  oroboro-relay/oroboro-core.js                     (OroboroPipeline via relay_driver.js)
  epilepsy-sim/code/sponge.py                       (BookkeepingSponge, observer)
Loop structure, feature mappings and clustering glue follow Oroboro/research/combined-report/integrated-pass/integrated_pass.py;
every departure is listed in ADAPT below and printed on the Page."""
import sys, os, json, subprocess, math, copy
import numpy as np
REPO = "/workspace/oroboro-method/repos/"
sys.path.insert(0, REPO + "Oroboro/research/metastasis-native"); sys.path.insert(0, REPO + "epilepsy-sim/code")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from nodes import N, SRC
from edges import E as E_EXPLICIT
from oro_native import PrinciplesGate, LevyLedger, Dictator, Transcriber, Genesis, Nexus, make_env, load_params, KINDS
from oro_mesh import PolarityMesh, Edge, IonicOrigin
from sponge import BookkeepingSponge
CORE = REPO + "oroboro-relay/oroboro-core.js"
DRIVER = REPO + "Oroboro/research/combined-report/integrated-pass/relay_driver.js"
P = load_params(REPO + "Oroboro/research/metastasis-native/params.json")
NAT = P["native"]; ALPHA, GAIN, LEVY_GAIN = NAT["damper_alpha"], NAT["damper_gain"], NAT["levy_gain"]
W_LEVY = P["levy_weights"]; REST = P["homeostasis"]["rest_load"]
ALL = [n["id"] for n in N]; NODE = {n["id"]: n for n in N}
ACCESS_DATE = 2026.91

# ---------- static features by stated rules ----------
def tier_of(n):
    if n["tier"] is not None: return n["tier"]
    return max(SRC[s][1] for s in n["src"])
def date_of(n):
    if n["date"] is not None: return n["date"]
    ds = [SRC[s][2] for s in n["src"] if SRC[s][2] is not None]
    return min(ds) if ds else ACCESS_DATE
TIER = {i: tier_of(NODE[i]) for i in ALL}; DATE = {i: date_of(NODE[i]) for i in ALL}
CORR = {i: len(NODE[i]["src"]) for i in ALL}
order_by_date = sorted(ALL, key=lambda i: (DATE[i], i)); NOV = {i: k / (len(ALL) - 1) for k, i in enumerate(order_by_date)}
LEVY_BASE = {i: W_LEVY[NODE[i]["kind"]] * TIER[i] / 14.0 for i in ALL}      # kind weight x provenance multiplier [ADAPTATION]

# same_lever edges: star to the highest-Levy node of each lever tag (repo: generated from lever tags; star form is my choice)
def build_edges():
    E = [dict(x) for x in E_EXPLICIT]
    tags = {}
    for n in N:
        for t in n["lev"]: tags.setdefault(t, []).append(n["id"])
    for t, mem in sorted(tags.items()):
        if len(mem) < 2: continue
        hub = max(mem, key=lambda i: (LEVY_BASE[i], i))
        have = {(x["a"], x["b"]) for x in E} | {(x["b"], x["a"]) for x in E}
        for m in mem:
            if m != hub and (hub, m) not in have:
                E.append(dict(a=hub, b=m, type="same_lever", note="lever:" + t))
    return E
E_ALL = build_edges()
AGREE = {"support": 1.0, "mirror": 1.0, "same_lever": 0.4}

class Relay:
    def __init__(self, M):
        self.p = subprocess.Popen(["node", DRIVER, CORE, str(M)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    def tick(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n"); self.p.stdin.flush(); return json.loads(self.p.stdout.readline())
    def close(self): self.p.stdin.close(); self.p.wait()

def run_pipeline(active, corr_bonus=None, label="run", max_it=400, groups=None):
    """One full conjunctive pipeline over the active node set. Returns dict with gates, labels, weights, mesh, history."""
    ids = list(active); idx = {k: i for i, k in enumerate(ids)}; M = len(ids); kind = [NODE[i]["kind"] for i in ids]
    corr_bonus = corr_bonus or {}
    E = [x for x in E_ALL if x["a"] in idx and x["b"] in idx]
    A = np.zeros((M, M)); deg = np.zeros(M); opp = np.zeros(M)
    for x in E:
        a, b = idx[x["a"]], idx[x["b"]]; deg[a] += 1; deg[b] += 1
        if x["type"] in AGREE: A[a, b] = A[b, a] = max(A[a, b], AGREE[x["type"]])
        else: opp[a] += 1; opp[b] += 1
    ctr = [x for x in E if x["type"] == "contradict"]; sup = [x for x in E if x["type"] == "supersede"]
    # contradiction resolution (repo rule): a clear node supporting BOTH endpoints
    resolved = {}
    for x in ctr:
        a, b = idx[x["a"]], idx[x["b"]]
        r = [ids[k] for k in range(M) if A[k, a] >= 1.0 and A[k, b] >= 1.0 and kind[k] == "clear"]
        if r: resolved[(x["a"], x["b"])] = r
    repaired = set(resolved) | {(x["a"], x["b"]) for x in sup}
    def build_mesh(rep):
        nodes = ["GENESIS"] + ids; medges = []; owner = []
        for k, x in enumerate(E):
            if x["type"] in AGREE:
                m = f"m{k}"; nodes.append(m)
                medges += [Edge(x["a"], m, kind="agree"), Edge(m, x["b"], kind="agree")]; owner += [k, k]
            else:
                ed = Edge(x["a"], x["b"], kind=x["type"]); ed.repaired = (x["a"], x["b"]) in rep
                medges.append(ed); owner.append(k)
        par = {i: i for i in ids}
        def f(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for x in E: par[f(x["a"])] = f(x["b"])
        comps = {}
        for i in ids: comps.setdefault(f(i), []).append(i)
        for c in comps.values():
            hub = max(c, key=lambda i: (deg[idx[i]], i))
            nodes.append(f"g_{hub}"); medges += [Edge("GENESIS", f"g_{hub}", kind="genesis"), Edge(f"g_{hub}", hub, kind="genesis")]; owner += [-1, -1]
        mesh = PolarityMesh(nodes, medges, IonicOrigin()); mesh.assign_charges_from("GENESIS", +1); mesh.process_polarities()
        return mesh, owner, len(comps)
    def stats(mesh, owner):
        lk = {}
        for ed, k in zip(mesh.edges, owner):
            if k < 0: continue
            lk[k] = lk.get(k, True) and ed.locked
        lock = np.zeros(M); tot = np.zeros(M); fr = []
        for k, ok in lk.items():
            x = E[k]
            for z in (x["a"], x["b"]): tot[idx[z]] += 1; lock[idx[z]] += ok
            if not ok: fr.append(k)
        return np.where(tot > 0, lock / np.maximum(tot, 1), 1.0), fr, lk
    mesh0, owner, ncomp = build_mesh(set()); lock0, fr0, _ = stats(mesh0, owner)
    mesh, owner, _ = build_mesh(repaired); lockf, fr, lk = stats(mesh, owner)
    inversion = mesh.inversion_holds(); frust_level = len(fr) / max(1, len(E))
    corr = np.array([min(3, CORR[i] + corr_bonus.get(i, 0)) for i in ids], float)
    nov = np.array([NOV[i] for i in ids]); ten = np.minimum(1.0, opp / (1 + deg) + (1 - lockf)); coh = 0.5 * np.minimum(1.0, corr / 3.0) + 0.5 * lockf
    base_w = np.array([LEVY_BASE[i] for i in ids]); w = base_w / base_w.sum()
    genesis = Genesis(); nexus = Nexus(); pg = PrinciplesGate(); tr = Transcriber(); dic = Dictator(tr); led = LevyLedger(W_LEVY)
    for i, k in enumerate(ids): nexus.register(k, dict(kind=kind[i], mirror=genesis.mirror("observables", i)))
    nexus.register("state", dict(n_active=0, levy_pulse=0.0, frust_level=frust_level, pressure=0.0, principles=True, genesis_closed=True))
    relay = Relay(M); sponge = BookkeepingSponge()
    gate = np.full(M, -1); labels = list(ids); pressure = 0.0; n_prev = 0; iso = None; hist = []; vet_tot = 0; ema_prev = None
    crit_relay = 0; pulses = []
    for it in range(1, max_it + 1):
        env = make_env((n_prev, n_prev * 0.5e6), P, {"valuation_threshold": None}, pressure=pressure, damper_on=True, nexus_state=nexus.registry["state"])
        res_f = w / w.max()
        score = env["w"] @ np.vstack([nov, ten, coh, res_f]); score = pg.apply_score(score, env); thr = env["thr"]
        g = np.where(score >= thr, 2, np.where(score >= 0.5 * thr, 1, 0)); g2 = pg.veto(g, env); vet = int(((g == 2) & (g2 == 1)).sum()); vet_tot += vet; g = g2
        for x in sup: g[idx[x["a"]]] = 0
        counts = {k: 0 for k in KINDS}
        for i in np.where(g > 0)[0]: counts[kind[i]] += 1
        entries = dic.stream(it, counts); pulse = led.assess(entries)
        ema = led.ema if led.ema is not None else pulse
        lspike = max(0.0, (pulse - ema) / ema) if ema > 0 else 0.0; led.ema = (1 - ALPHA) * ema + ALPHA * pulse
        gf = np.array([{2: 1.0, 1: 0.5, 0: 0.1}[int(v)] for v in g]); bs = base_w * gf; bs = bs / bs.max()
        Aiso = A.copy()
        if iso is not None:
            memb = np.array([labels[i] == iso for i in range(M)]); Aiso[np.ix_(memb, ~memb)] = 0; Aiso[np.ix_(~memb, memb)] = 0
        rs = Aiso.sum(1, keepdims=True); An = np.where(rs > 0, Aiso / np.maximum(rs, 1e-12), 0)
        wn = 0.5 * bs + 0.5 * (An @ (w / w.max()))
        for x in sup: a, b = idx[x["a"]], idx[x["b"]]; wn[b] += wn[a]; wn[a] = 0.0
        wn = wn / wn.sum()
        adm = g > 0; nl = list(ids); order = sorted(range(M), key=lambda i: (-wn[i], ids[i]))
        for _ in range(60):
            ch = False
            for i in order:
                if not adm[i]: continue
                sc = {nl[i]: wn[i]}
                for j in np.where(A[i] > 0)[0]:
                    if adm[j]: sc[nl[j]] = sc.get(nl[j], 0) + A[i, j] * wn[j]
                best = max(sc.items(), key=lambda kv: (kv[1], kv[0]))[0]
                if best != nl[i]: nl[i] = best; ch = True
            if not ch: break
        sizes = {}
        for i in range(M):
            if adm[i]: sizes[nl[i]] = sizes.get(nl[i], 0) + 1
        unattached = set()
        for i in range(M):
            if adm[i] and sizes[nl[i]] < 3:
                sc = {}
                for j in np.where(A[i] > 0)[0]:
                    if adm[j] and sizes[nl[j]] >= 3: sc[nl[j]] = sc.get(nl[j], 0) + A[i, j] * wn[j]
                if sc: nl[i] = max(sc.items(), key=lambda kv: (kv[1], kv[0]))[0]
                else: unattached.add(ids[i])      # no admitted neighbour cluster of size>=3
        for i in range(M):
            if not adm[i]: nl[i] = "_recycled"
        sizes2 = {}
        for i in range(M):
            if adm[i]: sizes2[nl[i]] = sizes2.get(nl[i], 0) + 1
        cl = sorted(set(l for l in nl if l != "_recycled"))
        whole = {c: int(round(1e5 * sum(wn[i] for i in range(M) if nl[i] == c))) for c in cl}
        local = {}
        den = (0.5 * bs + 0.5 * (An @ (w / w.max()))).sum()
        for c in cl:
            memb = np.array([nl[i] == c for i in range(M)]); Ai = A * np.outer(memb, memb); r = Ai.sum(1, keepdims=True)
            Ain = np.where(r > 0, Ai / np.maximum(r, 1e-12), 0); wl = 0.5 * bs + 0.5 * (Ain @ (w / w.max())); wl = wl / den
            local[c] = {"flights": int(round(1e5 * wl[memb].sum())), "status": "ok"}
        out = relay.tick({"register": {c: {"flights": whole[c], "status": "ok"} for c in cl},
                          "radio": [NODE[ids[i]]["text"] for i in range(M) if adm[i]], "local": local})
        iso = out["isolated"]; crit_relay = sum(1 for c in out["critical"] if c)
        n_now = int((g == 2).sum()); spike = max(0.0, (n_now - REST) / REST)
        pn = (1 - ALPHA) * pressure + ALPHA * GAIN * (spike + LEVY_GAIN * lspike)
        census_delta = sum(abs(local[c]["flights"] - whole[c]) for c in cl) / 1e5
        sponge.step(dict(part_census=sum(local[c]["flights"] for c in cl) / 1e5, nexus_census=sum(whole.values()) / 1e5, levy_inc=pulse, heat_inc=len(fr) * (1 if it == 1 else 0.0) + (1 if iso else 0), load=(n_now + int((g == 1).sum())) / REST))
        nexus.register("state", dict(n_active=n_now, levy_pulse=pulse, frust_level=frust_level, pressure=pn, principles=True, genesis_closed=all(k in nexus.registry for k in ids)))
        nexus.telemeter(it, dict(n_active=n_now, sum_epi_int=int(1e6 * float(wn.sum()))))
        dw = float(np.abs(wn - w).max()); dp = abs(pn - pressure); same = (gate == g).all() and labels == nl
        hist.append(dict(it=it, thr=float(thr), H=float(env["H"]), committed=n_now, buffered=int((g == 1).sum()), recycled=int((g == 0).sum()), vetoes=vet,
                         pulse=float(pulse), levy_spike=float(lspike), pressure=float(pn), relay_pressure=float(out["pressure"]), relay_limit=float(out["limit"]),
                         relay_coherent=bool(out["coherent"]), isolated=iso, n_clusters=len(cl), dw=dw, dp=dp, census_delta=float(census_delta)))
        gate, w, labels, pressure, n_prev = g, wn, nl, pn, n_now
        unatt_final = unattached
        if it > 3 and same and dw < 1e-9 and dp < 1e-9: break
    relay.close()
    res = dict(label=label, ids=ids, gate=[int(x) for x in gate], labels=labels, w=[float(x) for x in w], iterations=it,
               converged=bool(hist[-1]["dw"] < 1e-9 and hist[-1]["dp"] < 1e-9), hist=hist, vetoes=vet_tot,
               frust=[(E[k]["a"], E[k]["b"], E[k]["type"]) for k in fr], frust_before=[(E[k]["a"], E[k]["b"], E[k]["type"]) for k in fr0],
               locked=[(E[k]["a"], E[k]["b"], E[k]["type"]) for k, ok in lk.items() if ok and E[k]["type"] in ("contradict", "supersede")],
               resolved={f"{a}|{b}": v for (a, b), v in resolved.items()}, supersede=[(x["a"], x["b"], x["note"]) for x in sup],
               lock_frac={ids[i]: float(lockf[i]) for i in range(M)}, nov={ids[i]: float(nov[i]) for i in range(M)},
               ten={ids[i]: float(ten[i]) for i in range(M)}, coh={ids[i]: float(coh[i]) for i in range(M)},
               unattached=sorted(unatt_final), inversion=bool(inversion), n_comp=ncomp, frust_level=float(frust_level),
               levy_total=float(led.total_weight), transcriber=dict(n=len(tr.chronicles), critical=len(tr.anonymous_log), kinds=list(tr.CRITICAL)),
               relay_critical_texts=int(crit_relay), sponge=None, genesis_closed=all(k in nexus.registry for k in ids))
    sponge.finish(dict(levy_total=led.total_weight))
    res["sponge"] = dict(fill_final={k: float(sponge.fill[k]) for k in sponge.fill}, inflow={k: float(sponge.inflow[k]) for k in sponge.inflow},
                         out={k: float(sponge.out[k]) for k in sponge.out}, spill={k: float(sponge.spill[k]) for k in sponge.spill}, sat_steps={k: int(sponge.sat[k]) for k in sponge.sat},
                         conservation_ok=bool(getattr(sponge, "x", True)) )
    return res

def cluster_table(res):
    ids = res["ids"]; cl = {}
    for i, k in enumerate(ids):
        if res["labels"][i] != "_recycled": cl.setdefault(res["labels"][i], []).append(k)
    return cl
