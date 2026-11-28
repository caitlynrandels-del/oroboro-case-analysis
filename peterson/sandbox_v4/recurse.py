"""Recursive loop + observable equivalence (t118u). Isolate each consensus cluster -> reduce (its induced relations only) ->
process (the FULL concurrent sandbox on that part alone) -> reconcile delta (part observables vs the same observables in the whole run)
-> recombine (union of parts). Parts that split again are recursed once more (depth 2)."""
import json, collections
from sandbox import run, V0, R0
D = json.load(open("sandbox_runs.json")); AN = json.load(open("sandbox_analysis.json"))
ids = AN["ids"]
parts = [c["members"] for c in AN["clusters"]] + [[s] for s in AN["singletons"]]
def observables(r):
    return dict(gate=r["final"]["gate"], rel={k: v["locked"] for k, v in r["rel_state"].items()}, labels=r["final"]["labels"])
def compare_runs(whole_key="main|cold_uniform|s0", seed=0, start="cold_uniform"):
    W = observables(D[whole_key]); res = []; rec_gate = {}; rec_rel = {}; sub = []
    for p in parts:
        r = run(seed, start, subset=set(p)); o = observables(r); rec_gate.update(o["gate"]); rec_rel.update(o["rel"])
        labs = collections.Counter(l for l in o["labels"].values() if l != "_recycled")
        sub.append(dict(part=p[0] if len(p) == 1 else f"{len(p)} vars ({p[0]}...)", size=len(p), status=r["status"], ticks=r["ticks"],
                        sub_clusters=sorted(labs.values(), reverse=True), sub_members={l: [i for i, x in o["labels"].items() if x == l] for l in labs}))
    gate_diff = {i: (W["gate"][i], rec_gate[i]) for i in ids if W["gate"][i] != rec_gate[i]}
    lost = sorted(k for k in W["rel"] if k not in rec_rel); added = sorted(k for k in rec_rel if k not in W["rel"])
    lock_flip = {k: (W["rel"][k], rec_rel[k]) for k in W["rel"] if k in rec_rel and W["rel"][k] != rec_rel[k]}
    lost_con = [k for k in lost if k.endswith("|contradict")]
    whole_frust = sorted(k for k, v in W["rel"].items() if not v and k.endswith("|contradict"))
    part_frust = sorted(k for k, v in rec_rel.items() if not v and k.endswith("|contradict"))
    return dict(whole=whole_key, n_parts=len(parts), gate_agreement=1 - len(gate_diff) / len(ids), gate_diff=gate_diff,
                relations_whole=len(W["rel"]), relations_recombined=len(rec_rel), lost_relations=len(lost), lost_contradictions=lost_con,
                lock_flips=lock_flip, whole_frustrated_contradictions=whole_frust, recombined_frustrated_contradictions=part_frust,
                frustration_lost=sorted(set(whole_frust) - set(part_frust)), frustration_added=sorted(set(part_frust) - set(whole_frust)),
                commits_whole=sum(1 for g in W["gate"].values() if g == 2), commits_recombined=sum(1 for g in rec_gate.values() if g == 2), parts=sub)
out = dict(depth1=[compare_runs("main|cold_uniform|s0", 0, "cold_uniform"), compare_runs("main|cold_random|s3", 3, "cold_random")])
# depth 2: recurse into any part that split into >=2 sub-clusters of size >=2
d2 = []
for p in out["depth1"][0]["parts"]:
    big = [m for m in p["sub_members"].values() if len(m) >= 2]
    if len(big) >= 2:
        for m in big:
            r = run(0, "cold_uniform", subset=set(m)); labs = collections.Counter(l for l in r["final"]["labels"].values() if l != "_recycled")
            d2.append(dict(parent=p["part"], size=len(m), members=m, sub_clusters=sorted(labs.values(), reverse=True), status=r["status"]))
out["depth2"] = d2
json.dump(out, open("sandbox_recursion.json", "w"), indent=1, ensure_ascii=False)
for c in out["depth1"]:
    print(c["whole"], "gate agree", round(c["gate_agreement"], 3), c["gate_diff"], "lost rel", c["lost_relations"], "of", c["relations_whole"], "lost contradictions", c["lost_contradictions"])
    print("  lock flips", c["lock_flips"]); print("  frust lost", c["frustration_lost"], "added", c["frustration_added"]); print("  commits", c["commits_whole"], c["commits_recombined"])
    for p in c["parts"]: print("   ", p["part"], p["size"], p["status"], p["sub_clusters"])
for x in d2: print("D2", x["parent"], x["size"], x["sub_clusters"], x["status"])
