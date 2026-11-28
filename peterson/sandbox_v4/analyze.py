import json, itertools, collections
import numpy as np, networkx as nx
from sandbox import run, V0, R0
D = json.load(open("sandbox_runs.json"))
ids = [v["id"] for v in V0]; idx = {k: i for i, k in enumerate(ids)}; M = len(ids); byid = {v["id"]: v for v in V0}
MAIN = [k for k in D if k.startswith("main|")]
def cocluster(keys):
    C = np.zeros((M, M))
    for k in keys:
        lab = D[k]["final"]["labels"]
        for a in range(M):
            la = lab[ids[a]]
            if la == "_recycled": continue
            for b in range(a, M):
                if lab[ids[b]] == la: C[a, b] += 1; C[b, a] = C[a, b] if a != b else C[a, b]
    return C / len(keys)
C = cocluster(MAIN)
def cores(C, thr):
    G = nx.Graph(); G.add_nodes_from(range(M))
    for a in range(M):
        for b in range(a + 1, M):
            if C[a, b] >= thr: G.add_edge(a, b)
    return sorted([sorted(c) for c in nx.connected_components(G)], key=lambda c: -len(c))
core = cores(C, 0.9); core_of = {}
for ci, c in enumerate(core):
    for i in c: core_of[i] = ci
def name(c):
    toks = collections.Counter()
    from sandbox import TAGS
    for i in c:
        for t in TAGS[ids[i]]["obj"] | TAGS[ids[i]]["place"]: toks[t] += 1
    return ", ".join(t for t, _ in toks.most_common(4))
clusters = []
for ci, c in enumerate(core):
    if len(c) < 2: continue
    inside = [C[a, b] for a, b in itertools.combinations(c, 2)]
    clusters.append(dict(core=ci, size=len(c), tokens=name(c), members=[ids[i] for i in c], min_cocluster=float(min(inside)), mean_cocluster=float(np.mean(inside))))
singles = [ids[c[0]] for c in core if len(c) == 1]
# variant sensitivity: Rand index of each run's partition vs the main consensus cores
def rand(lab):
    agree = tot = 0
    for a, b in itertools.combinations(range(M), 2):
        s1 = core_of[a] == core_of[b]; s2 = lab[ids[a]] == lab[ids[b]] and lab[ids[a]] != "_recycled"; agree += (s1 == s2); tot += 1
    return agree / tot
sens = collections.defaultdict(list)
for k, r in D.items(): sens[k.split("|")[0] + "|" + k.split("|")[1]].append(rand(r["final"]["labels"]))
sens = {k: dict(mean=float(np.mean(v)), min=float(np.min(v))) for k, v in sens.items()}
# locks / frustration over main runs
rel = collections.defaultdict(lambda: dict(n=0, locked=0, repaired=0, frust_build=0))
for k in MAIN:
    for key, st in D[k]["rel_state"].items():
        d = rel[key]; d["n"] += 1; d["locked"] += st["locked"]; d["repaired"] += st["repaired"]; d["frust_build"] += st["frustrated_at_build"]
pair_types = collections.defaultdict(set); pair_basis = collections.defaultdict(list)
for r in R0: kk = "~".join(sorted((r["a"], r["b"]))); pair_types[kk].add(r["type"]); pair_basis[kk].append(r["basis"])
contr = {k.split("|")[0]: v for k, v in rel.items() if k.endswith("|contradict")}
locks = dict(contradict_always_locked=sorted(k for k, v in contr.items() if v["locked"] == v["n"] and v["repaired"] == 0),
             contradict_sometimes_frustrated={k: dict(frustrated_runs=v["n"] - v["locked"], repaired_runs=v["repaired"], frustrated_at_build=v["frust_build"], of=v["n"]) for k, v in contr.items() if v["locked"] < v["n"] or v["frust_build"] > 0},
             support_pairs=sum(1 for k in pair_types if "stated_support" in pair_types[k]),
             support_always_locked=sorted(k.split("|")[0] for k, v in rel.items() if k.endswith("|agree") and "stated_support" in pair_types[k.split("|")[0]] and v["locked"] == v["n"]),
             agree_frustrated_any={k.split("|")[0]: v["n"] - v["locked"] for k, v in rel.items() if k.endswith("|agree") and v["locked"] < v["n"]},
             agree_total=sum(1 for k in rel if k.endswith("|agree")), total_locked_frac=float(np.mean([v["locked"] / v["n"] for v in rel.values()])))
# drift: gate oscillation inside the cycle, gate disagreement across runs, core membership weakness
gate_osc = collections.Counter(); gate_runs = collections.defaultdict(collections.Counter)
for k in MAIN:
    for i, gs in D[k]["gate_set"].items():
        if len(gs) > 1: gate_osc[i] += 1
        gate_runs[i][D[k]["final"]["gate"][i]] += 1
drift = dict(gate_oscillating={i: c for i, c in gate_osc.items()}, gate_mixed_across_runs={i: dict(c) for i, c in gate_runs.items() if len(c) > 1},
             weak_members=[dict(id=ids[i], best_partner=ids[int(np.argsort(-C[i])[1])], freq=float(np.sort(C[i])[-2])) for i in range(M) if np.sort(C[i])[-2] < 0.9],
             commits={i: c[2] for i, c in gate_runs.items() if c[2]})
# signed knots (stated support/contradict only) through HER PolarityMesh: balanced -> two faces; frustrated -> no consistent split
from oro_mesh import PolarityMesh, Edge, IonicOrigin
S = nx.Graph()
for kk, ty in pair_types.items():
    a, b = kk.split("~")
    if "stated_contradict" in ty or "stated_support" in ty: S.add_edge(a, b)
knots = []
for comp in sorted(nx.connected_components(S), key=lambda c: -len(c)):
    comp = sorted(comp); sub = [kk for kk in pair_types if set(kk.split("~")) <= set(comp) and pair_types[kk] & {"stated_contradict", "stated_support"}]
    n_con = sum("stated_contradict" in pair_types[kk] for kk in sub)
    nodes = ["GENESIS"] + comp; es = []
    for kk in sub:
        a, b = kk.split("~")
        if "stated_support" in pair_types[kk]: m = "m:" + kk; nodes.append(m); es += [Edge(a, m, kind="agree"), Edge(m, b, kind="agree")]
        if "stated_contradict" in pair_types[kk]: es.append(Edge(a, b, kind="contradict"))
    es.append(Edge("GENESIS", comp[0], kind="genesis"))
    mesh = PolarityMesh(nodes, es, IonicOrigin()); mesh.assign_charges_from("GENESIS", +1); mesh.process_polarities()
    fr = [(e.node_a, e.node_b, e.kind) for e in mesh.edges if not e.locked]
    faces = {+1: [], -1: []}
    for x in comp: faces[mesh.charge[x]].append(x)
    knots.append(dict(members=comp, n_support=len(sub) - n_con + sum(1 for kk in sub if pair_types[kk] >= {"stated_support", "stated_contradict"}), n_contradict=n_con,
                      balanced=not fr, frustrated=fr, face_plus=faces[-1], face_minus=faces[+1], inversion_holds=mesh.inversion_holds(),
                      roles={x: byid[x]["role"] for x in comp}))
disputed = [k for k in knots if k["n_contradict"] > 0]
n_bal = sum(k["balanced"] for k in disputed)
# face / cluster coupling: do faces of different knots share consensus clusters?
face_core = []
for kn in disputed:
    for fname in ("face_plus", "face_minus"):
        face_core.append(dict(knot=disputed.index(kn), face=fname, cores=sorted({core_of[idx[x]] for x in kn[fname]})))
fired = collections.Counter()
for k in MAIN:
    for f, v in D[k]["fired"].items(): fired[f] += v
fired_variants = {var: dict(sum((collections.Counter(D[k]["fired"]) for k in D if k.startswith(var + "|")), collections.Counter())) for var in ("polar_mesh", "niche_off", "chrono_novelty")}
conv = collections.Counter(f"{k.split('|')[0]}|{k.split('|')[1]}: {D[k]['status']}" for k in D)
ticks = {k: D[k]["ticks"] for k in D}
out = dict(n_runs=len(D), main_runs=len(MAIN), clusters=clusters, singletons=singles, sensitivity=sens, locks=locks, drift=drift, knots=knots,
           disputed_knots=len(disputed), balanced_disputed=n_bal, joint_face_combinations=2 ** n_bal, face_core=face_core, fired=dict(fired), fired_variants=fired_variants,
           convergence=dict(conv), ticks_range=[min(ticks.values()), max(ticks.values())],
           cocluster=C.tolist(), ids=ids, pair_basis={k: v for k, v in pair_basis.items() if pair_types[k] & {"stated_contradict"}})
json.dump(out, open("sandbox_analysis.json", "w"), indent=1, ensure_ascii=False)
for c in clusters: print(c["core"], c["size"], round(c["min_cocluster"], 2), c["tokens"], c["members"])
print("singletons", singles); print("sens", sens); print("conv", dict(conv))
print("contradict always locked", locks["contradict_always_locked"]); print("contradict frustrated", locks["contradict_sometimes_frustrated"])
print("support locked", len(locks["support_always_locked"]), "/", locks["support_pairs"], "agree frustrated any", len(locks["agree_frustrated_any"]), "/", locks["agree_total"], "locked frac", locks["total_locked_frac"])
print("drift osc", drift["gate_oscillating"]); print("mixed", drift["gate_mixed_across_runs"]); print("weak", drift["weak_members"]); print("commits", drift["commits"])
for k in disputed: print("KNOT", len(k["members"]), "con", k["n_contradict"], "bal", k["balanced"], "fr", k["frustrated"], "\n  +", k["face_plus"], "\n  -", k["face_minus"])
print("disputed", len(disputed), "balanced", n_bal); print("face_core", face_core); print("fired", dict(fired)); print(fired_variants)
