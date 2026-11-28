#!/usr/bin/env python3
"""Run the ecosystem tank. Every parameter is configurable: JSON config file (--config) and/or CLI overrides (--set key=value, JSON-parsed).
  python3 runner.py --case ramsey --seeds 3 --set proximity_threshold=0.6 --set 'levy_weights={"colonize":5}'
  python3 runner.py --ensemble            # the full set of seeds/configs used for the Page (parallel)
Cases: ramsey | peterson | both (shared tank)."""
import sys, os, json, pickle, argparse, itertools, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "out", "runs"); os.makedirs(OUT, exist_ok=True)
PRIMARY = 20261128

def make_cases(name):
    import cases
    if name == "ramsey": return [cases.build_ramsey()]
    if name == "peterson": return [cases.build_peterson()]
    if name == "both": return [cases.build_ramsey(), cases.build_peterson()]
    raise SystemExit("unknown case " + name)

def run_one(job):
    case, variant, cfg = job
    import tank
    fn = os.path.join(OUT, f"{case}__{variant}__{cfg['seed']}.pkl")
    if os.path.exists(fn) and not os.environ.get("FORCE"): return fn
    t = time.time(); tk = tank.Tank(make_cases(case), cfg)
    try: res = tk.run()
    except Exception as ex:
        res = None
    if res is None:
        if tk.relay: tk.relay.close()
        pickle.dump(dict(failed=True, case=case, variant=variant, cfg=cfg), open(fn, 'wb')); return fn
    res["wall_s"] = time.time() - t; res["case"] = case; res["variant"] = variant
    pickle.dump(res, open(fn, "wb")); return fn

VARIANTS = {   # name -> cfg overrides (relative to default); every one is a stated parameter change
    "default": {},
    "prox0.4": dict(proximity_threshold=0.4), "prox0.6": dict(proximity_threshold=0.6),
    "oasis0.55": dict(oasis_threshold=0.55), "oasis0.75": dict(oasis_threshold=0.75),
    "buf0.35": dict(buffer_fraction=0.35),
    "move0.5": dict(movement_scale=0.5), "move2": dict(movement_scale=2.0),
    "rs0.5": dict(rs_scale=0.5), "rs2": dict(rs_scale=2.0), "tau0.5": dict(tau_scale=0.5), "tau2": dict(tau_scale=2.0),
    "levy_flat": dict(levy_weights=dict(clear=1, detach=1, fail=1, colonize=1, exit=1, extract=1)), "levy_colx2": dict(levy_weights=dict(clear=1, detach=7, fail=2, colonize=28, exit=4, extract=4)),
    "w_tension": dict(oasis_weights=[0.2, 0.4, 0.2, 0.2]),
    "nopopups": dict(popups=False), "popups_heavy": dict(p_obs=0.04, p_flip=0.06, p_snip=0.06, p_reseed=0.02),
    "nofish": dict(use_fish=False), "noprox": dict(use_prox=False), "noling": dict(use_ling=False),
}
def ensemble_jobs(case, n_default=16, n_var=4):
    jobs = []
    for v, ov in VARIANTS.items():
        n = n_default if v == "default" else n_var
        for k in range(n): jobs.append((case, v, dict(ov, seed=PRIMARY + k)))
    return jobs

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--case", default="ramsey"); ap.add_argument("--config"); ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--seeds", type=int, default=1); ap.add_argument("--seed", type=int, default=PRIMARY); ap.add_argument("--variant", default="cli"); ap.add_argument("--ensemble", action="store_true")
    ap.add_argument("--workers", type=int, default=7); ap.add_argument("--cases", default="ramsey,peterson,both"); a = ap.parse_args()
    if a.ensemble:
        import multiprocessing as mp
        jobs = []
        for cs in a.cases.split(","): jobs += ensemble_jobs(cs, 16 if cs != "both" else 8, 4 if cs != "both" else 2)
        t = time.time()
        with mp.Pool(a.workers) as pool:
            for i, fn in enumerate(pool.imap_unordered(run_one, jobs)): print(i + 1, len(jobs), os.path.basename(fn), round(time.time() - t), flush=True)
    else:
        cfg = json.load(open(a.config)) if a.config else {}
        for kv in a.set: k, v = kv.split("=", 1); cfg[k] = json.loads(v)
        for k in range(a.seeds):
            c = dict(cfg, seed=a.seed + k); fn = run_one((a.case, a.variant, c)); r = pickle.load(open(fn, "rb"))
            print(fn, "steady@", r["steady_tick"], "ticks", r["ticks"], "clusters", len(set(r["labels"])), "popups", len(r["pop_log"]), "wall", round(r["wall_s"], 1))
