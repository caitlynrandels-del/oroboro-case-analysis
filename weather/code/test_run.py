import sys, time; sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, "/workspace/weather-eco/code")
import tank, build_cases as BC
c = BC.build_case(BC.load_day(sys.argv[1])); t = time.time()
tk = tank.Tank([c], dict(seed=20261130)); r = tk.run()
print("N", c.N, "steady", r["steady_tick"], "ticks", r["ticks"], "clusters", len(set(r["labels"])), "popups", len(r["pop_log"]), "wall", round(time.time() - t, 1))
