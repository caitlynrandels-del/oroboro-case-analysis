import sys, time, collections; sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, "/workspace/weather-eco/code")
import tank, build_cases as BC
D = BC.load_day(sys.argv[1])
for kw in [dict(), dict(rs_scale=2), dict(rs_scale=3), dict(rs_scale=3, tau_scale=2), dict(rs_scale=4, tau_scale=2)]:
    c = BC.build_case(D); tk = tank.Tank([c], dict(seed=20261130, **kw)); r = tk.run()
    sz = sorted(collections.Counter(r["labels"]).values(), reverse=True)
    print(kw, "steady", r["steady_tick"], "clusters", len(sz), "sizes", sz[:10], "singletons", sum(1 for s in sz if s == 1))
