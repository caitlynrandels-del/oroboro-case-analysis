#!/usr/bin/env python3
"""Aggregate the ensemble: consensus clusters, stability (sticks / drifts / locks), locks, Levy, overlaps, MIDI, binary, comparison with the sequential pass."""
import sys, os, glob, json, pickle, collections
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cases, overlaps, midi_eval, binary_analysis, tank
OUT = os.path.join(HERE, "out"); os.makedirs(OUT + "/midi", exist_ok=True)
def load_runs():
    R = collections.defaultdict(lambda: collections.defaultdict(list)); fails = collections.Counter()
    for f in sorted(glob.glob(OUT + "/runs/*.pkl")):
        r = pickle.load(open(f, "rb"))
        if r.get("failed"): fails[(r["case"], r["variant"])] += 1; continue
        R[r["case"]][r["variant"]].append(r)
    return R, fails
def rand(a, b):
    a = np.asarray(a); b = np.asarray(b); iu = np.triu_indices(len(a), 1); return float(((a[:, None] == a[None, :])[iu] == (b[:, None] == b[None, :])[iu]).mean())
def cut(co, thr=0.5):
    D = 1 - co; np.fill_diagonal(D, 0); D = (D + D.T) / 2; return fcluster(linkage(squareform(D, checks=False), "average"), thr, "distance")
def mean_co(runs, n0, idx=None):
    idx = np.arange(n0) if idx is None else np.asarray(idx)
    return np.mean([r["co"][np.ix_(idx, idx)] for r in runs], axis=0)
def seq_ramsey():
    r = json.load(open("/workspace/ramsey/oro/result.json"))["W"]; return dict(zip(r["ids"], r["labels"])), dict(zip(r["ids"], r["gate"]))
def seq_peterson():
    p = json.load(open("/workspace/oroboro-research/state_summary/peterson_pass/peterson_pass_result.json"))["B_role_kinds"]
    lab = {n["id"]: (n["cluster"] if n["cluster"] is not None else "_none") for n in p["nodes"]}; gm = {"recycle": 0, "buffer": 1, "commit": 2}; gate = {n["id"]: gm.get(n["gate"], n["gate"]) for n in p["nodes"]}
    return lab, gate
def compare_seq(ids, part, gate_frac, seq_lab, seq_gate):
    common = [i for i in ids if i in seq_lab]; ix = [ids.index(i) for i in common]
    el = [part[k] for k in ix]
    # sequential partition (excluding recycled as its own class)
    sl = [str(seq_lab[i]) for i in common]
    ri = rand(el, sl)
    # moved items: map each sequential cluster to its majority ecosystem cluster
    maj = {}
    for c in set(sl):
        m = [el[k] for k, s in enumerate(sl) if s == c]; maj[c] = collections.Counter(m).most_common(1)[0][0]
    moved = [common[k] for k in range(len(common)) if sl[k] not in ("_recycled", "_none") and el[k] != maj[sl[k]]]
    gate_eco = [int(np.argmax(gate_frac[k])) for k in ix]; conf = collections.Counter((int(seq_gate[i]), g) for i, g in zip(common, gate_eco))
    return dict(n_common=len(common), rand=ri, moved=moved, n_seq_clusters=len(set(sl) - {"_recycled", "_none"}), gate_confusion={f"seq{a}->eco{b}": v for (a, b), v in sorted(conf.items())},
                seq_commit=[i for i in common if seq_gate[i] == 2], eco_commit=[common[k] for k, g in enumerate(gate_eco) if g == 2])
def analyse(case_name, R, case, seq=None):
    runs = R[case_name]["default"]; n0 = case.N; ids = case.ids
    co = mean_co(runs, n0); lab = cut(co); counts = collections.Counter(lab)
    order = [c for c, _ in counts.most_common()]; name = {c: f"C{k + 1}" for k, c in enumerate([c for c in order if counts[c] >= 2])}
    clusters = []
    for c in order:
        mem = [i for i in range(n0) if lab[i] == c]
        if len(mem) < 2: continue
        sub = co[np.ix_(mem, mem)]; coh = float((sub.sum() - len(mem)) / (len(mem) * (len(mem) - 1)))
        per_run = [float(np.mean([(r["co"][np.ix_(mem, mem)].sum() - len(mem)) / (len(mem) * (len(mem) - 1))])) for r in runs]
        gf = np.mean([r["gate_frac"][:n0][mem] for r in runs], axis=0); smean = np.mean([r["s_mean"][:n0][mem] for r in runs], axis=0)
        P = np.mean([r["pos_mean"][:n0][mem] for r in runs], axis=0)
        cen = (P.mean(0) * case.rs * np.array([1, 1, 1 / case.zs])).tolist()
        dom = collections.Counter((case.node[ids[i]].get("dom") or case.node[ids[i]].get("domain") or "?") for i in mem)
        clusters.append(dict(name=name[c], size=len(mem), members=[ids[i] for i in mem], cohesion=coh, persist=float(np.mean([p >= 0.5 for p in per_run])), min_run_cohesion=float(min(per_run)),
                             commit_frac=float(gf[:, 2].mean()), buffer_frac=float(gf[:, 1].mean()), levy_mass=float(sum(case.levy_base[i] for i in mem)), mean_sal=float(smean.mean()), centroid=cen, domains=dict(dom)))
    singles = [ids[i] for i in range(n0) if counts[lab[i]] == 1]
    stick = {}
    for i in range(n0):
        mem = [j for j in range(n0) if lab[j] == lab[i] and j != i]
        stick[ids[i]] = float(np.mean(co[i, mem])) if mem else 0.0
    # pairwise stability across default runs
    pair_stab = np.mean([r["co"][:n0, :n0] >= 0.5 for r in runs], axis=0)
    # variants
    var_rows = []
    for v, rr in R[case_name].items():
        c2 = mean_co(rr, n0); l2 = cut(c2); preserved = []
        for cl in clusters:
            ix = [ids.index(m) for m in cl["members"]]; sub = c2[np.ix_(ix, ix)]; preserved.append(float((sub.sum() - len(ix)) / (len(ix) * (len(ix) - 1))) >= 0.5)
        var_rows.append(dict(variant=v, runs=len(rr), rand_vs_default=rand(lab, l2), n_clusters=int((np.bincount(l2)[1:] >= 2).sum()), steady_frac=float(np.mean([r["steady"] for r in rr])),
                             mean_steady_tick=float(np.mean([r["steady_tick"] for r in rr if r["steady_tick"]])) if any(r["steady_tick"] for r in rr) else None,
                             clusters_preserved=int(sum(preserved)), of=len(clusters), levy=float(np.mean([r["levy_total"] for r in rr]))))
    # locks
    lk = collections.defaultdict(list)
    for r in runs:
        for k, v in r["edge_lock"].items(): lk[k].append(v)
    typed = {(e["a"], e["b"], e["type"]): e for e in case.edges}; contra = []; emergent = []
    for k, v in lk.items():
        a, b, t = k.split("|")
        if "SYN." in a or "SYN." in b: continue
        if t in ("contradict", "supersede"):
            e = typed.get((a, b, t)); contra.append(dict(a=a, b=b, type=t, lock=float(np.mean(v)), runs=len(v), note=(e or {}).get("note", ""), resolved_by=runs[0]["resolved"].get(f"{a}|{b}", [])))
        elif t == "support" and (a, b, t) not in typed and (b, a, t) not in typed:
            emergent.append(dict(a=a, b=b, lock=float(np.mean(v)), runs=len(v)))
    contra.sort(key=lambda x: x["lock"])
    frus = sorted([dict(a=k.split("|")[0], b=k.split("|")[1], type=k.split("|")[2], lock=float(np.mean(v)), runs_locked=int(round(sum(v)))) for k, v in lk.items() if "SYN." not in k and float(np.mean(v)) < 0.5], key=lambda x: x["lock"])
    gate_all = np.mean([r["gate_frac"][:n0] for r in runs], axis=0)
    out = dict(frustrated_typed=frus, case=case_name, n=n0, n_runs=len(runs), steady_frac=float(np.mean([r["steady"] for r in runs])), steady_ticks=[r["steady_tick"] for r in runs], mean_ticks=float(np.mean([r["ticks"] for r in runs])),
               clusters=clusters, singles=singles, stick=stick, labels={ids[i]: name.get(lab[i], "single") for i in range(n0)}, label_int=[int(x) for x in lab],
               variants=var_rows, contradictions=contra, emergent_bonds=sorted(emergent, key=lambda x: -x["lock"])[:15], n_emergent=len(emergent),
               levy=dict(mean=float(np.mean([r["levy_total"] for r in runs])), sd=float(np.std([r["levy_total"] for r in runs])), per_run=[r["levy_total"] for r in runs]),
               transcriber=dict(n=float(np.mean([r["transcriber"]["n"] for r in runs])), critical=float(np.mean([r["transcriber"]["critical"] for r in runs]))),
               sponge=dict(inflow={k: float(np.mean([r["sponge"]["inflow"][k] for r in runs])) for k in runs[0]["sponge"]["inflow"]}, spill={k: float(np.mean([r["sponge"]["spill"][k] for r in runs])) for k in runs[0]["sponge"]["spill"]}),
               gate_mean=dict(commit=float(gate_all[:, 2].mean()), buffer=float(gate_all[:, 1].mean()), recycle=float(gate_all[:, 0].mean())),
               gate_node={ids[i]: gate_all[i].tolist() for i in range(n0)}, H=float(np.mean([r["H_final"] for r in runs])), frust=float(np.mean([r["frust_final"] for r in runs])))
    out["co_mean"] = co; out["pair_stab"] = pair_stab; out["gate_all"] = gate_all
    out["s_mean"] = np.mean([r["s_mean"][:n0] for r in runs], axis=0); out["pos_mean"] = np.mean([r["pos_mean"][:n0] for r in runs], axis=0)
    out["pos_sd"] = np.std([r["pos_mean"][:n0] for r in runs], axis=0)
    # drift: anchored -> |pos - anchor| in metres; floaters -> across-run position sd (m)
    anc = case.anchor; hasA = np.isfinite(anc[:, 0]); disp = {}
    for i in range(n0):
        zs = np.array([1, 1, 1 / case.zs])
        if hasA[i]: a = anc[i] / case.rs * np.array([1, 1, case.zs]); disp[ids[i]] = float(np.linalg.norm((out["pos_mean"][i] - a) * zs) * case.rs)
        else: disp[ids[i]] = float(np.linalg.norm(out["pos_sd"][i] * zs) * case.rs)
    out["drift"] = disp; out["has_anchor"] = hasA.tolist()
    out["pos_units"] = {ids[i]: (out["pos_mean"][i] * case.rs * np.array([1, 1, 1 / case.zs]) * (np.array([1, 1, 1]) if case.name == "ramsey" else np.array([1e-3, 1e-3, 1]))).round(2).tolist() for i in range(n0)}
    # popups
    pl = collections.Counter(); att = []
    for r in runs:
        for p in r["pop_log"]: pl[p["type"]] += 1
        syn = [i for i, s in enumerate(r["synthetic"]) if s]
        for i in syn:
            c_ = r["co"][i, :n0]; att.append(float(c_.max()) >= 0.5)
    out["popups"] = dict(counts=dict(pl), per_run=float(np.mean([len(r["pop_log"]) for r in runs])), synthetic_attach_frac=float(np.mean(att)) if att else None, n_synth=len(att))
    prim = [r for r in runs if r["cfg"]["seed"] == 20261128][0]; out["popup_log_primary"] = prim["pop_log"]; out["primary_seed"] = 20261128
    if seq: out["seq_compare"] = compare_seq(ids, list(lab), gate_all, *seq)
    return out

def shared_analysis(R, ram, pet, cr, cp):
    runs = R["both"]["default"]; nr, npt = cr.N, cp.N; N0 = nr + npt
    co = mean_co(runs, N0); lab = cut(co)
    ids_r = list(range(nr)); ids_p = list(range(nr, N0))
    lr = [lab[i] for i in ids_r]; lp = [lab[i] for i in ids_p]
    out = dict(runs=len(runs), steady_frac=float(np.mean([r["steady"] for r in runs])), rand_ramsey_vs_solo=rand(lr, ram["label_int"]), rand_peterson_vs_solo=rand(lp, pet["label_int"]))
    # cross-case co-membership (structural only)
    cross = []
    for i in ids_r:
        for j in ids_p:
            if co[i, j] >= 0.5: cross.append((cr.ids[i], cp.ids[j - nr], float(co[i, j])))
    out["cross_pairs"] = sorted(cross, key=lambda x: -x[2])[:20]; out["n_cross_pairs"] = len(cross)
    g = np.mean([r["gate_frac"][:N0] for r in runs], axis=0)
    out["gate_mean_ramsey"] = dict(commit=float(g[:nr, 2].mean()), buffer=float(g[:nr, 1].mean()), recycle=float(g[:nr, 0].mean())); out["gate_mean_peterson"] = dict(commit=float(g[nr:, 2].mean()), buffer=float(g[nr:, 1].mean()), recycle=float(g[nr:, 0].mean()))
    out["gate_mean_solo_ramsey"] = ram["gate_mean"]; out["gate_mean_solo_peterson"] = pet["gate_mean"]
    # which clusters of the shared tank mix cases
    mixed = []
    for c in set(lab):
        mem = [i for i in range(N0) if lab[i] == c]
        if len(mem) >= 3 and any(i < nr for i in mem) and any(i >= nr for i in mem): mixed.append(dict(size=len(mem), ramsey=[cr.ids[i] for i in mem if i < nr], peterson=[cp.ids[i - nr] for i in mem if i >= nr]))
    out["mixed_clusters"] = mixed; out["levy_mean"] = float(np.mean([r["levy_total"] for r in runs]))
    out["chron_top_primary"] = [r for r in runs if r["cfg"]["seed"] == 20261128][0]["chron_top"][:6]
    return out

def overlap_report(case, an, seq_lab):
    ids = case.ids; idx = {k: i for i, k in enumerate(ids)}
    ov = overlaps.run(case, seq_labels=seq_lab, co=an["co_mean"], ids_index=idx)
    sweep = {f"{a}x/{b}x": n for (a, b), n in overlaps.sweep(case, seq_labels=seq_lab, co=an["co_mean"], ids_index=idx).items()}
    sp = overlaps.same_place(case)
    return dict(overlaps=ov, sweep=sweep, same_place=sp[:25], n=len(ov), n_unlinked=sum(o["unlinked"] for o in ov), n_tight=sum(o["precision"] <= (60 if case.name == "ramsey" else 1.0) for o in ov))

if __name__ == "__main__":
    R, fails = load_runs(); print({k: {v: len(x) for v, x in d.items()} for k, d in R.items()}, dict(fails))
    cr, cp = cases.build_ramsey(), cases.build_peterson()
    sr, sp_ = seq_ramsey(), seq_peterson()
    ram = analyse("ramsey", R, cr, sr); pet = analyse("peterson", R, cp, sp_)
    both = shared_analysis(R, ram, pet, cr, cp)
    ov_r = overlap_report(cr, ram, sr[0]); ov_p = overlap_report(cp, pet, sp_[0])
    # MIDI
    midi = {}
    for nm, cs, an, kind in (("ramsey", cr, ram, "ramsey"), ("peterson", cp, pet, "peterson")):
        res = dict(s_mean=an["s_mean"], pos_mean=an["pos_mean"]); rows = midi_eval.encode(cs, res, kind); ch = midi_eval.chords(rows)
        midi_eval.save(f"{OUT}/midi/{nm}_ecosystem.mid", rows)
        capt = {r["id"] for r in rows if r["capture"]}; com = {cs.ids[i] for i in range(cs.N) if an["gate_all"][i, 2] >= 0.5}
        top_s = {r["id"] for r in sorted(rows, key=lambda r: -r["vel"])[:max(1, len(capt))]}
        midi[nm] = dict(rows=rows, chords=ch[:8], n_capture=len(capt), capture=sorted(capt), commit_ge_half=sorted(com), capture_and_commit=sorted(capt & com),
                        vel_hist=np.histogram([r["vel"] for r in rows], bins=[0, 25, 50, 75, 100, 128])[0].tolist(), atp_total=sum(r["atp"] for r in rows), fountain_max=max(r["fountain_m"] for r in rows))
    # binary
    old = json.load(open(OUT + "/summary.json")) if os.path.exists(OUT + "/summary.json") and os.environ.get("REUSE_BINARY") else None
    bin_r = old["binary"]["ramsey"] if old else binary_analysis.ramsey_note(cr); bq = binary_analysis.peterson_quotes(cp)
    from scipy.cluster.hierarchy import linkage as lk_, fcluster as fc_
    from scipy.spatial.distance import squareform as sf_
    qid = bq["qids"]; Mq = bq["ncd"]; lq = fc_(lk_(sf_(Mq, checks=False), "average"), len(pet["clusters"]) + 1, "maxclust")
    ix = {k: i for i, k in enumerate(cp.ids)}; eco = [pet["label_int"][ix[q]] for q in qid]
    bin_p = dict(groups=bq["groups"], n_quotes=len(qid), rand_ncd_vs_ecosystem=rand(list(lq), eco), n_ncd_clusters=int(len(set(lq))), nearest=[], per={k: {m: v[m] for m in ("chars", "rho_Z", "LZn", "rho_R", "case_rate")} for k, v in bq["per"].items()})
    iu = np.argwhere(np.triu(np.ones_like(Mq), 1) > 0); pairs = sorted([(Mq[a, b], qid[a], qid[b]) for a, b in iu])[:8]
    bin_p["nearest"] = [dict(ncd=float(p[0]), a=p[1], b=p[2], co=float(pet["co_mean"][ix[p[1]], ix[p[2]]])) for p in pairs]
    summ = dict(ramsey={k: v for k, v in ram.items() if k not in ("co_mean", "pair_stab", "gate_all", "s_mean", "pos_mean", "pos_sd")}, peterson={k: v for k, v in pet.items() if k not in ("co_mean", "pair_stab", "gate_all", "s_mean", "pos_mean", "pos_sd")},
                shared=both, overlaps=dict(ramsey=ov_r, peterson=ov_p), midi=midi, binary=dict(ramsey=bin_r, peterson=bin_p), fails={f"{a}|{b}": v for (a, b), v in fails.items()})
    json.dump(summ, open(OUT + "/summary.json", "w"), default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o), indent=1)
    pickle.dump(dict(ram=ram, pet=pet), open(OUT + "/arrays.pkl", "wb")); print("done")
