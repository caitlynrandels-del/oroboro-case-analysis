import json, time, sys
from sandbox import run
SEEDS = list(range(10)); out = {}
t0 = time.time()
base = run(0, "cold_uniform"); out["main|cold_uniform|s0"] = base
warm = base["final"]
for s in SEEDS:
    for st in ("cold_uniform", "cold_random", "warm"):
        k = f"main|{st}|s{s}"
        if k in out: continue
        out[k] = run(s, st, warm=warm)
    out[f"polar_mesh|cold_uniform|s{s}"] = run(s, "cold_uniform", mesh_mode="polar")
    out[f"niche_off|cold_uniform|s{s}"] = run(s, "cold_uniform", niche=False)
    out[f"chrono_novelty|cold_uniform|s{s}"] = run(s, "cold_uniform", novelty="chrono")
json.dump(out, open("sandbox_runs.json", "w"), ensure_ascii=False)
for k, r in out.items():
    h = r["history"][-1]; f = r["fired"]
    print(f"{k:34s} ticks={r['ticks']:3d} {r['status']:20s} C/B/R={h['commit']}/{h['buffer']}/{h['recycle']} clusters={h['n_clusters']} frust={h['frust_level']:.3f} rep={h['repaired']} adapt={h['adapted']} iso={f['delta_isolate']} veto={f['pg_veto']} nrep={f['niche_repair']} nreb={f['niche_rebuild']}")
print("elapsed", time.time() - t0)
