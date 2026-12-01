"""v2 ensemble: windows x modes x variants x seeds. Results -> out/v2/runs/. Every parameter change is a named variant (ecosystem/runner.py VARIANTS) or a WX_CFG override."""
import sys, os, time, pickle, json, multiprocessing as mp
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_wx_cases as BW
OUT = "/workspace/weather-eco/out/v2/runs"; os.makedirs(OUT, exist_ok=True); PRIMARY = 20261130
EVENTS = ["E1", "E2", "E3", "E4", "E5", "E6"]; STUDY = EVENTS + ["C1", "C2"]
def windows(): return [w["id"] for w in json.load(open("/workspace/weather-eco/code/wx_manifest.json"))["windows"]]
VARS_EVERYDAY = ["default", "rs0.5", "rs2", "tau0.5", "tau2", "prox0.4", "prox0.6", "nopopups", "popups_heavy", "noling"]
VARS_MIXED = ["default", "rs0.5", "rs2", "tau2", "nopopups"]
def jobs(quick=False):
    import runner; V = runner.VARIANTS; J = []
    for w in windows():
        for v in VARS_EVERYDAY:
            for k in range(8 if v == "default" else 2): J.append((w, "everyday", v, dict(V[v], seed=PRIMARY + k), {}))
        for k in range(4): J.append((w, "null", "default", dict(seed=PRIMARY + k), dict(shuffle_nov=True, shuffle_seed=k + 1)))
        if w in STUDY:
            for v in VARS_MIXED:
                for k in range(6 if v == "default" else 2): J.append((w, "mixed", v, dict(V[v], seed=PRIMARY + k), {}))
            for k in range(2): J.append((w, "mixed", "sevscale", dict(seed=PRIMARY + k), dict(rs=120000.0, tau=120.0)))   # severe-study scale (rs 120 km, tau 120 min) applied to the merged case
    return J
def run(j):
    w, mode, v, cfg, ccfg = j; fn = f"{OUT}/{w}__{mode}__{v}__{cfg['seed']}.pkl"
    if os.path.exists(fn): return fn
    import tank
    c = BW.build_wx_case(w, "mixed" if mode == "mixed" else "everyday", ccfg); t = time.time(); tk = tank.Tank([c], cfg)
    try: res = tk.run()
    except Exception as ex:
        if tk.relay: tk.relay.close()
        res = dict(failed=True, err=repr(ex))
    res.update(win=w, mode=mode, variant=v, wall_s=time.time() - t, case_cfg=ccfg, N0=c.N, case_info=c.info)
    pickle.dump(res, open(fn, "wb")); return fn
if __name__ == "__main__":
    J = jobs(); print(len(J), "jobs", flush=True); t = time.time()
    with mp.Pool(int(os.environ.get("WORKERS", 7))) as p:
        for i, fn in enumerate(p.imap_unordered(run, J, chunksize=1)):
            if i % 25 == 0: print(i + 1, len(J), os.path.basename(fn), round(time.time() - t), flush=True)
