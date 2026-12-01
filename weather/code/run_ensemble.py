"""Ensemble over study days x modes x variants x seeds. Every parameter change is a named variant (see ecosystem/runner.py VARIANTS). Results -> out/runs/."""
import sys, os, time, pickle, json, multiprocessing as mp
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as BC
OUT = "/workspace/weather-eco/out/runs"; os.makedirs(OUT, exist_ok=True); PRIMARY = 20261130
def variants():
    import runner; return runner.VARIANTS
BLIND = dict(drop_doms=["tor", "hw", "warn"])
def jobs():
    V = variants(); days = [e["id"] for e in json.load(open("/workspace/weather-eco/code/study_days.json"))]; J = []
    keep_blind = ["default", "rs0.5", "rs2", "tau0.5", "tau2", "prox0.4", "prox0.6"]
    for d in days:
        for v, ov in V.items():
            for k in range(8 if v == "default" else 3): J.append((d, "whole", v, dict(ov, seed=PRIMARY + k), {}))
        for v in keep_blind:
            for k in range(8 if v == "default" else 3): J.append((d, "blind", v, dict(V[v], seed=PRIMARY + k), BLIND))
        for k in range(4): J.append((d, "null", "default", dict(seed=PRIMARY + k), dict(BLIND, env_shuffle=True, env_seed=k + 1)))
    return J
def run(j):
    d, mode, v, cfg, ccfg = j; fn = f"{OUT}/{d}__{mode}__{v}__{cfg['seed']}.pkl"
    if os.path.exists(fn): return fn
    import tank
    c = BC.build_case(BC.load_day(d), ccfg, seed=0); t = time.time(); tk = tank.Tank([c], cfg)
    try: res = tk.run()
    except Exception as ex:
        if tk.relay: tk.relay.close()
        res = dict(failed=True, err=repr(ex))
    res.update(day=d, mode=mode, variant=v, wall_s=time.time() - t, case_cfg=ccfg, N0=c.N)
    pickle.dump(res, open(fn, "wb")); return fn
if __name__ == "__main__":
    J = jobs(); print(len(J), "jobs", flush=True); t = time.time()
    with mp.Pool(7) as p:
        for i, fn in enumerate(p.imap_unordered(run, J)):
            if i % 25 == 0: print(i + 1, len(J), os.path.basename(fn), round(time.time() - t), flush=True)
