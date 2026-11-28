#!/usr/bin/env python3
"""ECOSYSTEM TANK [ADAPTATION]. One shared 3-D space-time state. Every component acts on the shared state EVERY tick (synchronous update:
all components read state_t, write increments, then the increments are applied together). No stage ordering. Outcomes = steady state.
Repo components used UNCHANGED (read-only clones in /workspace/oroboro-method/repos): Genesis, Nexus, Transcriber, Dictator, LevyLedger,
PrinciplesGate, make_env (Oasis weights/threshold + homeostasis + damper)  [metastasis-native/oro_native.py]; PolarityMesh/Edge/IonicOrigin
[oro_mesh.py]; OroboroPipeline relay (isolate most-drifted, recombine) via relay_driver.js [oroboro-relay]; BookkeepingSponge [epilepsy-sim].
NOTE: a file named oroboro_ecosystem.py does NOT exist on the box or in any caitlynrandels-del clone (searched); this file is new.
Cast (fish tank mapping): water = salience diffusion over the proximity+typed graph; plants = NaCl mesh bonds that thicken when locked and
decay when frustrated; fish = Dictator/Oasis foragers that bite what scores high (Oasis score = appetite) and are chronicled by the
Transcriber; cleaner fish = relay isolate/recombine; sponge = absorbs levy/heat/load; homeostasis+damper = water temperature."""
import sys, os, json, math, copy, subprocess, random
import numpy as np
R = "/workspace/oroboro-method/repos/"
sys.path.insert(0, R + "Oroboro/research/metastasis-native"); sys.path.insert(0, R + "epilepsy-sim/code")
from oro_native import PrinciplesGate, LevyLedger, Dictator, Transcriber, Genesis, Nexus, make_env, load_params, KINDS
from oro_mesh import PolarityMesh, Edge, IonicOrigin
from sponge import BookkeepingSponge
import ling
CORE = R + "oroboro-relay/oroboro-core.js"; DRIVER = R + "Oroboro/research/combined-report/integrated-pass/relay_driver.js"
PARAMS = load_params(R + "Oroboro/research/metastasis-native/params.json")

DEFAULT_CFG = dict(
    seed=20261128,                 # primary seed (Genesis origin of all randomness)
    proximity_threshold=0.50, cluster_resolution=1.0,      # coupling C_ij >= this joins two admitted observables in one patch
    oasis_threshold=0.65,          # commit threshold (params.json valuation_threshold)
    buffer_fraction=0.5,           # buffer if score >= buffer_fraction * threshold
    oasis_weights=[0.30, 0.25, 0.25, 0.20],   # novelty, tension, coherence, resonance (params.json 'weights')
    levy_weights=dict(PARAMS["levy_weights"]),
    movement_scale=1.0,            # multiplies every step (forces and noise)
    overlap_distance=None,         # wire overlap radius (case default if None), in case units (m)
    overlap_tau=None,              # wire overlap time gap (case default), minutes (Ramsey) / days (Peterson)
    rs_scale=1.0, tau_scale=1.0,   # sensitivity multipliers on the case's space and time scales
    dt=0.25, drag=1.0, max_step=0.5, spring_cap=1.0, temp0=0.010, temp_frust=0.010, anchor_k=2.0,
    k_agree=0.5, rest_agree=0.5, k_oppose=0.10, rest_oppose=1.0, k_chron=0.15, k_time=0.04, k_ling=0.3, rho=0.30, k_rep=1.0,
    neutral_spring=False,
    water_D=0.6, water_decay=0.10, water_src=0.10, bite_gain=0.5,
    fish_per_node=0.10, fish_speed=0.35, fish_radius=0.5, fish_cooldown=3, chron_window=8, chron_decay=0.97, chron_ripe=3.0,
    plant_eta=0.05, plant_decay=0.02, live_bond_cap=2,
    ling_topk=2, use_fish=True, use_prox=True, use_ling=True, use_relay=True,
    min_ticks=150, steady_rand=0.97, max_ticks=700, snap_every=25, snap_stable=3, sample_ticks=100,
    popups=True, popup_until=300, p_obs=0.012, p_flip=0.02, p_snip=0.02, p_reseed=0.006, flip_duration=40,
)
POP_LEX = ["amber", "cobalt", "delta", "ember", "fjord", "gable", "harbor", "indigo", "juniper", "kelp", "lantern", "meadow", "nickel", "orchid", "pebble", "quartz",
           "russet", "sable", "tundra", "umber", "violet", "willow", "xenon", "yarrow", "zephyr", "ledger", "ribbon", "signal", "threshold", "lattice", "anchor", "window", "river", "paper", "copper"]

def rand_index(a, b):
    a = np.asarray(a); b = np.asarray(b); n = len(a)
    if n < 2: return 1.0
    sa = a[:, None] == a[None, :]; sb = b[:, None] == b[None, :]; iu = np.triu_indices(n, 1)
    return float((sa[iu] == sb[iu]).mean())

class Relay:
    def __init__(self, M):
        self.p = subprocess.Popen(["node", DRIVER, CORE, str(M)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    def tick(self, msg): self.p.stdin.write(json.dumps(msg) + "\n"); self.p.stdin.flush(); return json.loads(self.p.stdout.readline())
    def close(self):
        try: self.p.stdin.close(); self.p.wait(timeout=5)
        except Exception: self.p.kill()

class Tank:
    """cases: list of Case objects thrown into the SAME water (a single case = the solo tank)."""
    def __init__(self, cases, cfg=None):
        self.cfg = copy.deepcopy(DEFAULT_CFG); self.cfg.update(cfg or {}); c = self.cfg
        self.cases = cases; self.rng = np.random.default_rng(c["seed"]); self.pyr = random.Random(c["seed"])
        self.ids = []; self.kind = []; self.levy_base = []; self.nov = []; self.corr = []; self.anchor = []; self.t0 = []; self.t1 = []; self.case_of = []
        self.text = []; self.synthetic = []; self.edges = []; self.rs = []; self.tau = []; self.zs = []; self.offset = []; self.AGREE = {}; self.MESH_AGREE = set(); self.repair = False
        off = np.zeros(3); self.case_offset = {}
        for k, cs in enumerate(cases):
            self.case_offset[cs.name] = off.copy()
            for i in range(cs.N):
                self.ids.append(cs.name[0] + ":" + cs.ids[i] if len(cases) > 1 else cs.ids[i]); self.kind.append(cs.kind[i]); self.levy_base.append(float(cs.levy_base[i])); self.nov.append(float(cs.nov[i]))
                self.corr.append(float(cs.corr[i])); a = cs.anchor[i] / (cs.rs * c["rs_scale"]); a = a * np.array([1, 1, cs.zs]); self.anchor.append(a + off)
                self.t0.append(cs.t0[i] / (cs.tau * c["tau_scale"])); self.t1.append(cs.t1[i] / (cs.tau * c["tau_scale"])); self.case_of.append(cs.name)
                self.text.append(cs.text[i]); self.synthetic.append(False)
            pre = (cs.name[0] + ":") if len(cases) > 1 else ""
            for e in cs.edges: e2 = dict(e); e2["a"] = pre + e["a"]; e2["b"] = pre + e["b"]; self.edges.append(e2)
            self.AGREE.update(cs.AGREE); self.MESH_AGREE |= set(pre + "" + x for x in [""]) if False else set(cs.MESH_AGREE); self.repair = self.repair or cs.repair_rule
            off = off + np.array([40.0, 0, 0])            # shared tank: cases sit 40 r_s apart (no spatial coupling across cases)
        self.fc = {cs.name: (cs.float_center / (cs.rs * c["rs_scale"])) * np.array([1, 1, cs.zs]) + self.case_offset[cs.name] for cs in cases}
        self.N0 = len(self.ids)
        for nm in ("kind", "levy_base", "nov", "corr", "t0", "t1"): setattr(self, nm, np.array(getattr(self, nm)) if nm != "kind" else getattr(self, nm))
        self.anchor = np.array(self.anchor); self.t0 = np.array(self.t0, float); self.t1 = np.array(self.t1, float)
        self.has_anchor = np.isfinite(self.anchor[:, 0])
        # initial positions: anchored at their anchor + small jitter, floaters at their case's house/bay centre + wide jitter (seeded)
        P = np.zeros((self.N0, 3))
        for i in range(self.N0):
            if self.has_anchor[i]: P[i] = self.anchor[i] + self.rng.normal(0, 0.1, 3)
            else: P[i] = self.fc[self.case_of[i]] + self.rng.normal(0, 0.4, 3)
        self.P = P; self.pop_log = []; self.flips = {}; self.tick_no = 0
        self.W_LEVY = c["levy_weights"]; self.REST = PARAMS["homeostasis"]["rest_load"]
        self.ALPHA, self.GAIN, self.LEVY_GAIN = PARAMS["native"]["damper_alpha"], PARAMS["native"]["damper_gain"], PARAMS["native"]["levy_gain"]
        self.levy_base = np.array(self.levy_base)
        self._rebuild_static(first=True)
        # fish
        nf = max(4, int(round(c["fish_per_node"] * self.N))); lo = self.P.min(0); hi = self.P.max(0)
        self.F = lo + self.rng.random((nf, 3)) * (hi - lo); self.F_last = [None] * nf; self.F_cool = np.zeros(nf, int); self.F_since = np.full(nf, 999)
        # shared components
        self.genesis = Genesis(); self.nexus = Nexus(); self.pg = PrinciplesGate(); self.tr = Transcriber(); self.dic = Dictator(self.tr); self.led = LevyLedger(self.W_LEVY)
        self.sponge = BookkeepingSponge(); self.relay = Relay(self.N) if c["use_relay"] else None
        self.nexus.register("state", dict(n_active=0, levy_pulse=0.0, frust_level=0.0, pressure=0.0, principles=True, genesis_closed=True))
        self.pressure = 0.0; self.n_prev = 0; self.iso = None; self.H = 1.0; self.frust_level = 0.0
        self.labels = [None] * self.N; self.s_reg = None; self.tele = []; self.mesh_cache = None; self.mesh_key = None; self.lockf = np.ones(self.N); self.edge_lock = {}
        self.co_sum = np.zeros((self.N, self.N)); self.co_n = 0; self.sample_start = None; self.snaps = []; self.steady_tick = None
        self.pos_sum = np.zeros((self.N, 3)); self.gate_sum = np.zeros((self.N, 3)); self.s_sum = np.zeros(self.N); self.lock_sum = {}; self.drift_sum = np.zeros(self.N)
        self.iso_log = []

    # ------------------------------------------------------------------
    @property
    def N(self): return len(self.ids)
    def _rebuild_static(self, first=False):
        """Static matrices that change only when a node is added (pop-up)."""
        c = self.cfg; N = self.N; self.idx = {k: i for i, k in enumerate(self.ids)}
        if not first:
            pass
        t0, t1 = self.t0, self.t1
        gap = np.maximum(0.0, np.maximum(t0[:, None], t0[None, :]) - np.minimum(t1[:, None], t1[None, :])); self.gap = gap
        self.cross = np.array([[a != b for b in self.case_of] for a in self.case_of])
        A = np.zeros((N, N)); self.deg = np.zeros(N); self.opp_deg = np.zeros(N); self.agree_e = []; self.opp_e = []; self.sup = []
        for e in self.edges:
            if e["a"] not in self.idx or e["b"] not in self.idx: continue
            a, b = self.idx[e["a"]], self.idx[e["b"]]; t = e["type"]
            if t in self.AGREE:
                A[a, b] = A[b, a] = max(A[a, b], self.AGREE[t]); self.deg[a] += 1; self.deg[b] += 1
                if t != "neutral" or c["neutral_spring"]: self.agree_e.append((a, b, self.AGREE[t]))
            else:
                self.opp_deg[a] += 1; self.opp_deg[b] += 1; self.deg[a] += 1; self.deg[b] += 1; self.opp_e.append((a, b))
                if t == "supersede": self.sup.append((a, b))
        self.A = A
        self.agree_ij = np.array([(a, b) for a, b, w in self.agree_e], int).reshape(-1, 2); self.agree_w = np.array([w for a, b, w in self.agree_e])
        self.opp_ij = np.array(self.opp_e, int).reshape(-1, 2)
        self.k_bond = np.full(len(self.agree_e), 0.5)
        # linguistic neighbours: top-k NCD partners among texts (within the same tank)
        tidx = [i for i in range(N) if self.text[i]]; L = []
        if c["use_ling"] and len(tidx) > 3:
            cache = getattr(self, "_ncd", {}); self._ncd = cache
            D = np.full((N, N), np.inf)
            for ai, a in enumerate(tidx):
                for b in tidx[ai + 1:]:
                    key = (self.text[a], self.text[b])
                    if key not in cache: cache[key] = ling.ncd(*key)
                    D[a, b] = D[b, a] = cache[key]
            for a in tidx:
                for b in np.argsort(D[a])[:c["ling_topk"]]:
                    if np.isfinite(D[a, b]): L.append((min(a, b), max(a, b)))
        self.ling_ij = np.array(sorted(set(L)), int).reshape(-1, 2)
        self.ncd_matrix = None
        if not first: self.mesh_key = None
    def _dist(self):
        """Dm: interval-based space-time distance in r_s units  = sqrt( |dX|^2 + (gap/tau)^2 )."""
        d = self.P[:, None, :] - self.P[None, :, :]; D2 = (d ** 2).sum(-1) + self.gap ** 2
        return np.sqrt(D2)

    # ------------------------------------------------------------------
    def _mesh(self, live_pairs):
        """NaCl polarity mesh on typed edges + 'ripe' live agree bonds. Cached by edge set; active charge flips applied each rebuild."""
        key = (frozenset(live_pairs), frozenset(self.flips.keys()), self.N)
        if key == self.mesh_key: return self.mesh_cache
        ids = self.ids; idx = self.idx; N = self.N
        E = [e for e in self.edges if e["a"] in idx and e["b"] in idx and (e["type"] in self.MESH_AGREE or e["type"] in ("contradict", "supersede"))]
        live = [dict(a=ids[a], b=ids[b], type="support", note="live bond (ripe)") for a, b in live_pairs]
        E = E + live
        # contradiction repair (repo rule, Ramsey pass): a 'clear' node that supports BOTH endpoints (typed agree weight 1) or a supersede edge
        resolved = {}
        if self.repair:
            for e in E:
                if e["type"] != "contradict": continue
                a, b = idx[e["a"]], idx[e["b"]]; r = [ids[k] for k in range(N) if self.A[k, a] >= 1.0 and self.A[k, b] >= 1.0 and self.kind[k] == "clear"]
                if r: resolved[(e["a"], e["b"])] = r
        repaired = set(resolved) | {(ids[a], ids[b]) for a, b in self.sup}
        nodes = ["GENESIS"] + list(ids); medges = []; owner = []
        for k, e in enumerate(E):
            if e["type"] in self.MESH_AGREE or e["type"] == "support" and e["note"] == "live bond (ripe)":
                m = f"m{k}"; nodes.append(m); medges += [Edge(e["a"], m, kind="agree"), Edge(m, e["b"], kind="agree")]; owner += [k, k]
            else:
                ed = Edge(e["a"], e["b"], kind=e["type"]); ed.repaired = (e["a"], e["b"]) in repaired; medges.append(ed); owner.append(k)
        par = {i: i for i in ids}
        def f(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        deg = {i: 0 for i in ids}
        for e in E: par[f(e["a"])] = f(e["b"]); deg[e["a"]] += 1; deg[e["b"]] += 1
        comps = {}
        for i in ids: comps.setdefault(f(i), []).append(i)
        for cm in comps.values():
            hub = max(cm, key=lambda i: (deg[i], i)); nodes.append(f"g_{hub}"); medges += [Edge("GENESIS", f"g_{hub}", kind="genesis"), Edge(f"g_{hub}", hub, kind="genesis")]; owner += [-1, -1]
        mesh = PolarityMesh(nodes, medges, IonicOrigin()); mesh.assign_charges_from("GENESIS", +1)
        for n_, _t in self.flips.items():
            if n_ in mesh.charge: mesh.charge[n_] *= -1
        mesh.process_polarities()
        lk = {}
        for ed, k in zip(mesh.edges, owner):
            if k < 0: continue
            lk[k] = lk.get(k, True) and ed.locked
        lock = np.zeros(N); tot = np.zeros(N); fr = []; el = {}
        for k, ok in lk.items():
            e = E[k]; a, b = idx[e["a"]], idx[e["b"]]
            for z in (a, b): tot[z] += 1; lock[z] += ok
            if e["type"] in ("contradict", "supersede", "support"): el[(e["a"], e["b"], e["type"])] = bool(ok)
            if not ok: fr.append(k)
        lockf = np.where(tot > 0, lock / np.maximum(tot, 1), 1.0)
        out = dict(lockf=lockf, edge_lock=el, n_frust=len(fr), n_edges=max(1, len(E)), resolved=resolved, charges={n_: mesh.charge[n_] for n_ in ids}, inversion=None, mesh=mesh)
        self.mesh_key = key; self.mesh_cache = out; return out

    # ------------------------------------------------------------------
    def popup(self):
        """Random pop-ups. Everything created here is a SYNTHETIC PLACEHOLDER, never a case fact. All are logged."""
        c = self.cfg; t = self.tick_no; rng = self.rng
        if rng.random() < c["p_obs"]:
            cs = self.cases[int(rng.integers(len(self.cases)))]; j = f"SYN.{sum(1 for x in self.synthetic if x) + 1:03d}"
            words = [POP_LEX[int(k)] for k in rng.integers(0, len(POP_LEX), 4)]; txt = "SYNTHETIC PLACEHOLDER: " + " ".join(words)
            kind = KINDS[int(rng.integers(len(KINDS)))]; pre = (cs.name[0] + ":") if len(self.cases) > 1 else ""; nid = pre + j
            lo = self.anchor[self.has_anchor & (np.array(self.case_of) == cs.name)]; place = lo[int(rng.integers(len(lo)))] if len(lo) else self.fc[cs.name]
            pos = place + rng.normal(0, 0.3, 3); tt = float(rng.choice(self.t0[np.array(self.case_of) == cs.name]))
            self.ids.append(nid); self.kind.append(kind); self.levy_base = np.append(self.levy_base, self.W_LEVY[kind] / 14.0); self.nov = np.append(self.nov, 0.5); self.corr = np.append(self.corr, 1.0)
            self.anchor = np.vstack([self.anchor, pos]); self.has_anchor = np.append(self.has_anchor, False)    # synthetic items float (anchor only used for start)
            self.t0 = np.append(self.t0, tt); self.t1 = np.append(self.t1, tt); self.case_of.append(cs.name); self.text.append(txt); self.synthetic.append(True)
            self.P = np.vstack([self.P, pos]); self.labels.append(None); self.lockf = np.append(self.lockf, 1.0)
            self.co_sum = np.pad(self.co_sum, ((0, 1), (0, 1))); self.pos_sum = np.vstack([self.pos_sum, [0, 0, 0]]); self.gate_sum = np.vstack([self.gate_sum, [0, 0, 0]])
            self.s_sum = np.append(self.s_sum, 0.0); self.drift_sum = np.append(self.drift_sum, 0.0)
            real = [i for i in range(self.N - 1) if not self.synthetic[i] and self.case_of[i] == cs.name]; targets = [real[int(k)] for k in rng.choice(len(real), size=int(rng.integers(1, 4)), replace=False)]
            links = []
            for tg in targets:
                ty = ["support", "same_lever", "contradict"][int(rng.integers(3))]; self.edges.append(dict(a=nid, b=self.ids[tg], type=ty, note="SYNTHETIC pop-up link")); links.append((self.ids[tg], ty))
            self.s = np.append(self.s, 0.05); self.e_bite = np.append(self.e_bite, 0.0); self.gate = np.append(self.gate, 0); self.s_reg = np.append(self.s_reg, 0.05)
            self.Cw = np.pad(self.Cw, ((0, 1), (0, 1))); self._rebuild_static()
            self.relay_resize()
            self.pop_log.append(dict(tick=t, type="new_observable", id=nid, synthetic=True, kind=kind, text=txt, links=links, note="synthetic placeholder; not a case fact"))
        if rng.random() < c["p_flip"]:
            real = [i for i in range(self.N) if not self.synthetic[i]]; k = real[int(rng.integers(len(real)))]; self.flips[self.ids[k]] = t + c["flip_duration"]; self.mesh_key = None
            self.pop_log.append(dict(tick=t, type="charge_flip", id=self.ids[k], until=t + c["flip_duration"], note="mesh charge of this entity inverted for flip_duration ticks"))
        if rng.random() < c["p_snip"]:
            words = [POP_LEX[int(k)] for k in rng.integers(0, len(POP_LEX), int(rng.integers(5, 10)))]; sn = " ".join(words); st = ling.stats(sn)
            tx = [i for i in range(self.N) if self.text[i] and not self.synthetic[i]]
            if tx:
                nn = [(ling.ncd(sn, self.text[i]), i) for i in tx]; d, j = min(nn); self.s[j] += 0.05
                self.pop_log.append(dict(tick=t, type="linguistic_snippet", synthetic=True, text=sn, bits=st["bits"], rho_R=round(st["rho_R"], 3), rho_Z=round(st["rho_Z"], 3), LZn=round(st["LZn"], 3),
                                         nearest_text_node=self.ids[j], ncd=round(d, 3), effect="+0.05 salience to nearest text node", note="synthetic snippet; not a case fact"))
        if rng.random() < c["p_reseed"]:
            new = int(self.rng.integers(1, 2 ** 31 - 1)); self.rng = np.random.default_rng(new)
            fl = [i for i in range(self.N) if not self.has_anchor[i]]; sel = [i for i in fl if self.rng.random() < 0.10]
            for i in sel: self.P[i] += self.rng.normal(0, 0.3, 3)
            self.F = self.F + self.rng.normal(0, 0.5, self.F.shape)
            self.pop_log.append(dict(tick=t, type="seed_perturbation", new_seed=new, moved_floaters=[self.ids[i] for i in sel], note="RNG re-seeded; 10% of floaters jolted by N(0,0.3 r_s); fish jostled"))
    def relay_resize(self):
        if self.relay: self.relay.close(); self.relay = Relay(self.N)

    # ------------------------------------------------------------------
    def run(self):
        c = self.cfg; N = self.N
        self.s = self.levy_base * 0 + 0.05; self.e_bite = np.zeros(N); self.gate = np.zeros(N, int); self.Cw = np.zeros((N, N)); self.s_reg = self.s.copy()
        self.last_popup = 0
        while self.tick_no < c["max_ticks"] + c["sample_ticks"]:
            self.tick_no += 1; self.step()
            if self.sample_start is None and self.tick_no >= c["max_ticks"]: self.sample_start = self.tick_no          # cap reached: sample anyway; steady flag stays None
            if self.steady_tick is None and self.tick_no >= c["min_ticks"] and self.tick_no >= self.last_popup + c["snap_every"] * c["snap_stable"] and self.is_steady(): self.steady_tick = self.tick_no; self.sample_start = self.tick_no
            if self.sample_start is not None and self.tick_no >= self.sample_start + c["sample_ticks"]: break
        if self.relay: self.relay.close()
        return self.result()
    def is_steady(self):
        if len(self.snaps) < self.cfg["snap_stable"]: return False
        last = self.snaps[-self.cfg["snap_stable"]:]; N = min(len(x) for x in last)
        return all(rand_index(last[0][:N], x[:N]) >= self.cfg["steady_rand"] for x in last[1:])

    def step(self):
        c = self.cfg; t = self.tick_no; dt = c["dt"] * c["movement_scale"]
        if c["popups"] and t <= c["popup_until"]:
            n_before = len(self.pop_log); self.popup()
            if len(self.pop_log) > n_before: self.last_popup = t
        for k in [k for k, u in self.flips.items() if u < t]: del self.flips[k]; self.mesh_key = None
        N = self.N; P = self.P; D = self._dist(); np.fill_diagonal(D, np.inf)
        Kp = np.exp(-D ** 2) if c["use_prox"] else np.zeros((N, N)); Kp[self.cross] = 0.0
        # ---- (1) plants: mesh on typed + ripe live bonds ----
        ripe = set()
        if c["chron_ripe"] is not None:
            iu = np.argwhere(np.triu(self.Cw >= c["chron_ripe"], 1) & (D <= 1.0))
            cnt = {}
            for a, b in sorted(map(tuple, iu), key=lambda p: -self.Cw[p[0], p[1]]):
                if cnt.get(a, 0) < c["live_bond_cap"] and cnt.get(b, 0) < c["live_bond_cap"]: ripe.add((int(a), int(b))); cnt[a] = cnt.get(a, 0) + 1; cnt[b] = cnt.get(b, 0) + 1
        M = self._mesh(ripe); lockf = M["lockf"]; self.lockf = lockf; self.frust_level = M["n_frust"] / M["n_edges"]
        # ---- (2) Oasis score = appetite (live tension/coherence/resonance) ----
        ten = np.minimum(1.0, self.opp_deg / (1 + self.deg) + (1 - lockf)); coh = 0.5 * np.minimum(1.0, self.corr / 3.0) + 0.5 * lockf
        res = self.s / max(self.s.max(), 1e-9)
        env = make_env((self.n_prev, self.n_prev * 0.5e6), PARAMS, {"valuation_threshold": c["oasis_threshold"]}, pressure=self.pressure, damper_on=True, nexus_state=self.nexus.registry["state"])
        w = np.array(c["oasis_weights"], float) / sum(c["oasis_weights"])
        if (1 - env["H"]) > PARAMS["salience"]["tension_hi"]: w = np.array(PARAMS["salience"]["weights_tension"]) / sum(PARAMS["salience"]["weights_tension"])
        score = w @ np.vstack([self.nov, ten, coh, res]); score = self.pg.apply_score(score, env); thr = env["thr"]
        g = np.where(score >= thr, 2, np.where(score >= c["buffer_fraction"] * thr, 1, 0)); g = self.pg.veto(g, env)
        for a, b in self.sup: g[a] = 0
        self.gate = g; self.H = env["H"]
        # ---- (3) fish: forage on appetite, bite, chronicle ----
        bites = np.zeros(N); counts = {k: 0 for k in KINDS}
        if c["use_fish"]:
            appetite = np.clip(score, 0, 1)
            for f in range(len(self.F)):
                if self.F_cool[f] > 0: self.F_cool[f] -= 1
                d = np.linalg.norm(P - self.F[f], axis=1); pr = np.nan_to_num(appetite * np.exp(-d ** 2 / 8.0)) + 1e-9; pr /= pr.sum()
                tg = int(self.rng.choice(N, p=pr)); vec = P[tg] - self.F[f]; nv = np.linalg.norm(vec)
                step = min(nv, c["fish_speed"] * c["movement_scale"]); self.F[f] += vec / max(nv, 1e-9) * step + self.rng.normal(0, 0.05, 3)
                if self.F_cool[f] == 0:
                    near = np.where(np.linalg.norm(P - self.F[f], axis=1) <= c["fish_radius"])[0]
                    near = [i for i in near if self.rng.random() < appetite[i]]
                    if near:
                        i = int(max(near, key=lambda q: appetite[q])); bites[i] += 1; self.F_cool[f] = c["fish_cooldown"]; counts[self.kind[i]] += 1
                        j = self.F_last[f]
                        if j is not None and j != i and self.F_since[f] <= c["chron_window"] and j < N: self.Cw[i, j] += 1; self.Cw[j, i] += 1
                        self.F_last[f] = i; self.F_since[f] = 0
                    else: self.F_since[f] += 1
                else: self.F_since[f] += 1
        entries = self.dic.stream(t, counts); pulse = self.led.assess(entries); ema = self.led.ema if self.led.ema is not None else pulse
        lspike = max(0.0, (pulse - ema) / ema) if ema > 0 else 0.0; self.led.ema = (1 - self.ALPHA) * ema + self.ALPHA * pulse
        self.e_bite = 0.97 * self.e_bite + bites; self.Cw *= c["chron_decay"]
        # ---- (4) water: salience diffusion (cleaner-fish quarantine cuts exchange for an isolated patch) ----
        Wm = np.maximum(Kp, self.A)
        if self.iso is not None:
            lab = np.array([l == self.iso for l in self.labels]); Wm = Wm.copy(); Wm[np.ix_(lab, ~lab)] = 0; Wm[np.ix_(~lab, lab)] = 0
        rs = Wm.sum(1); lap = (Wm @ self.s - rs * self.s) / (1 + rs)
        src = c["water_src"] * self.levy_base / max(self.levy_base.max(), 1e-9) + c["bite_gain"] * bites
        self.s = np.maximum(0.0, self.s + dt * (c["water_D"] * lap + src - c["water_decay"] * self.s))
        # ---- (5) forces on positions (all at once) ----
        Fv = np.zeros((N, 3)); X = P
        a_idx = np.where(self.has_anchor[:N])[0]; Fv[a_idx] += -c["anchor_k"] * (X[a_idx] - self.anchor[a_idx])
        if len(self.agree_ij):
            a, b = self.agree_ij[:, 0], self.agree_ij[:, 1]; d = X[b] - X[a]; L = np.linalg.norm(d, axis=1) + 1e-9
            kb = c["k_agree"] * self.agree_w * (0.3 + self.k_bond[: len(a)]); f = (kb * np.clip(L - c["rest_agree"], -c["rest_agree"], c["spring_cap"]) / L)[:, None] * d
            np.add.at(Fv, a, f); np.add.at(Fv, b, -f)
        if len(self.opp_ij):
            a, b = self.opp_ij[:, 0], self.opp_ij[:, 1]; d = X[b] - X[a]; L = np.linalg.norm(d, axis=1) + 1e-9; f = (c["k_oppose"] * np.clip(L - c["rest_oppose"], -c["rest_oppose"], c["spring_cap"]) / L)[:, None] * d
            np.add.at(Fv, a, f); np.add.at(Fv, b, -f)
        if len(self.ling_ij) and c["use_ling"]:
            a, b = self.ling_ij[:, 0], self.ling_ij[:, 1]; d = X[b] - X[a]; L = np.linalg.norm(d, axis=1) + 1e-9; f = (c["k_ling"] * np.clip(L - c["rest_agree"], -c["rest_agree"], c["spring_cap"]) / L)[:, None] * d
            np.add.at(Fv, a, f); np.add.at(Fv, b, -f)
        iu = np.argwhere(np.triu(self.Cw > 0.5, 1))
        if len(iu):
            a, b = iu[:, 0], iu[:, 1]; d = X[b] - X[a]; L = np.linalg.norm(d, axis=1) + 1e-9; f = (c["k_chron"] * np.minimum(1, self.Cw[a, b] / 4) * np.clip(L - c["rest_agree"], -c["rest_agree"], c["spring_cap"]) / L)[:, None] * d
            np.add.at(Fv, a, f); np.add.at(Fv, b, -f)
        # excluded volume
        dd = X[:, None, :] - X[None, :, :]; dist = np.linalg.norm(dd, axis=2) + 1e-9; np.fill_diagonal(dist, np.inf)
        ov = dist < c["rho"]
        np.fill_diagonal(dist, 1.0); 
        if ov.any():
            mag = np.where(ov, c["k_rep"] * (c["rho"] - dist) / dist, 0.0); Fv += (mag[:, :, None] * dd).sum(1)
        # time-affinity: floaters drift toward what happened at the same time (weak)
        fl = ~self.has_anchor[:N]
        if c["use_prox"] and fl.any():
            Kt = np.exp(-self.gap ** 2); Kt[self.cross] = 0; np.fill_diagonal(Kt, 0)
            tgt = (Kt[fl] @ X) / np.maximum(Kt[fl].sum(1, keepdims=True), 1e-9); has = Kt[fl].sum(1) > 1e-6
            dv = tgt - X[fl]; dn = np.linalg.norm(dv, axis=1, keepdims=True); dv = dv * np.minimum(1.0, c["spring_cap"] * 2 / np.maximum(dn, 1e-9)); Fv[fl] += (c["k_time"] * dv * has[:, None])
        T = c["temp0"] * (2 - self.H) + c["temp_frust"] * self.frust_level
        stepv = dt * Fv / c["drag"] + np.sqrt(2 * T * dt) * self.rng.normal(0, 1, (N, 3)); sn = np.linalg.norm(stepv, axis=1, keepdims=True)
        stepv = stepv * np.minimum(1.0, c["max_step"] / np.maximum(sn, 1e-12))          # stability guard: |step| <= max_step r_s per tick
        self.P = X + stepv
        # synthetic items: movement allowed but 'has_anchor' false -> float
        # ---- (6) plants thicken / decay ----
        if len(self.agree_ij):
            a, b = self.agree_ij[:, 0], self.agree_ij[:, 1]; lk = 0.5 * (lockf[a] + lockf[b]); eat = np.minimum(self.e_bite[a], self.e_bite[b]).clip(0, 1)
            self.k_bond = np.clip(self.k_bond + c["plant_eta"] * lk * (0.2 + eat) - c["plant_decay"] * self.k_bond, 0.0, 1.0) if len(self.k_bond) == len(a) else np.full(len(a), 0.5)
        # ---- (7) patches (label propagation, sticky init) ----
        adm = g > 0; C = 1 - (1 - Kp) * (1 - self.A) * (1 - 0.6 * np.minimum(1, self.Cw / 3.0)); C = np.where(C >= c["proximity_threshold"], C, 0.0); np.fill_diagonal(C, 0)
        wn = self.s / max(self.s.sum(), 1e-9); nl = ["_recycled"] * N
        import networkx as nx
        from networkx.algorithms.community import louvain_communities
        Gx = nx.Graph(); adm_i = [i for i in range(N) if adm[i]]; Gx.add_nodes_from(adm_i)
        sub = C[np.ix_(adm_i, adm_i)]; iu = np.argwhere(np.triu(sub > 0, 1))
        for p, q in iu: Gx.add_edge(adm_i[p], adm_i[q], weight=float(sub[p, q]))
        if Gx.number_of_edges():
            comms = louvain_communities(Gx, weight="weight", resolution=c["cluster_resolution"], seed=int(c["seed"]) % (2 ** 31))
        else: comms = [{i} for i in adm_i]
        for cm in comms:
            lab_ = self.ids[max(cm, key=lambda i: (wn[i], self.ids[i]))] if len(cm) >= 3 else "_unattached"
            for i in cm: nl[i] = lab_
        self.labels = nl; cl = sorted(set(l for l in nl if l not in ("_recycled", "_unattached")))
        # ---- (8) cleaner fish (relay): register whole vs local patch masses; isolate most drifted ----
        whole = {cc: int(round(1e5 * sum(wn[i] for i in range(N) if nl[i] == cc))) for cc in cl}
        local = {}; sden = max(self.s.sum(), 1e-9)
        for cc in cl:
            m_ = np.array([nl[i] == cc for i in range(N)]); lapout = np.zeros(N)
            if (~m_).any(): lapout[m_] = (Wm[np.ix_(m_, ~m_)] * (self.s[~m_][None, :] - self.s[m_][:, None])).sum(1) / (1 + rs[m_])
            local[cc] = {"flights": int(round(1e5 * max(0.0, (self.s[m_] - c["water_D"] * dt * lapout[m_]).sum()) / sden)), "status": "ok"}
        if self.relay and cl:
            out = self.relay.tick({"register": {cc: {"flights": whole[cc], "status": "ok"} for cc in cl}, "radio": [self.ids[i] for i in range(N) if adm[i]][:60], "local": local})
            self.iso = out["isolated"]
            if self.iso: self.iso_log.append((t, str(self.iso)))
            relay_p = out["pressure"]
        else: relay_p = 0.0; self.iso = None
        # ---- (9) homeostasis / damper / sponge / Nexus ----
        n_now = int((g == 2).sum()); spike = max(0.0, (n_now - self.REST) / self.REST)
        self.pressure = (1 - self.ALPHA) * self.pressure + self.ALPHA * self.GAIN * (spike + self.LEVY_GAIN * lspike)
        self.sponge.step(dict(part_census=sum(v["flights"] for v in local.values()) / 1e5, nexus_census=sum(whole.values()) / 1e5, levy_inc=pulse,
                              heat_inc=(self.frust_level * 2) + (1 if self.iso else 0), load=(n_now + int((g == 1).sum())) / self.REST))
        self.nexus.register("state", dict(n_active=n_now, levy_pulse=pulse, frust_level=self.frust_level, pressure=self.pressure, principles=True, genesis_closed=True))
        self.nexus.telemeter(t, dict(n_active=n_now, sum_epi_int=int(1e6 * float(self.s.sum())))); self.n_prev = n_now
        # delta reconciliation of the registry (damped; isolated patch not recombined this tick)
        free = np.ones(N)
        if self.iso is not None: free = np.array([0.0 if l == self.iso else 1.0 for l in nl])
        self.s_reg = self.s_reg + self.ALPHA * free * (self.s - self.s_reg); drift = np.abs(self.s - self.s_reg) / (self.s_reg + 1e-6)
        # ---- telemetry / sampling ----
        sp = self.sponge.fill; energy = float(((self.P - np.where(np.isfinite(self.anchor), self.anchor, self.P)) ** 2).sum()) if False else float(np.abs(Fv).sum())
        self.tele.append(dict(t=t, E=energy, n_clusters=len(cl), committed=n_now, buffered=int((g == 1).sum()), recycled=int((g == 0).sum()), H=float(self.H), thr=float(thr), pressure=float(self.pressure),
                              T=float(T), frust=float(self.frust_level), sponge_levy=float(sp["levy"]), flips=len(self.flips), N=N, fish_bites=int(bites.sum())))
        same_now = (np.array(nl)[:, None] == np.array(nl)[None, :]) & ~np.array([str(l).startswith("_") for l in nl])[:, None]
        if getattr(self, "win_co", None) is None or self.win_co.shape[0] != N: self.win_co = np.zeros((N, N)); self.win_n = 0
        self.win_co += same_now; self.win_n += 1
        if t % c["snap_every"] == 0:
            from scipy.cluster.hierarchy import linkage, fcluster
            from scipy.spatial.distance import squareform
            Dw = 1 - self.win_co / max(1, self.win_n); np.fill_diagonal(Dw, 0)
            part = [int(x) for x in fcluster(linkage(squareform(Dw, checks=False), "average"), 0.5, "distance")]; self.snaps.append(part); self.win_co = np.zeros((N, N)); self.win_n = 0
        if self.sample_start is not None:
            same = np.array([[a == b and not str(a).startswith("_") for b in nl] for a in nl]); self.co_sum += same; self.co_n += 1; self.pos_sum += self.P; self.s_sum += self.s
            for k_ in range(N): self.gate_sum[k_, int(g[k_])] += 1
            self.drift_sum += drift
            for key, ok in M["edge_lock"].items(): self.lock_sum.setdefault(key, [0, 0]); self.lock_sum[key][0] += ok; self.lock_sum[key][1] += 1

    # ------------------------------------------------------------------
    def result(self):
        n = max(1, self.co_n); N = self.N; real = [i for i in range(N) if not self.synthetic[i]]
        co = self.co_sum / n; pos = self.pos_sum / n; gate = self.gate_sum / n; ts = self.s_sum / n
        M = self.mesh_cache
        # final partition = average-linkage cut of the co-membership of the sampling window
        from scipy.cluster.hierarchy import linkage, fcluster
        from scipy.spatial.distance import squareform
        Dm = 1 - co; np.fill_diagonal(Dm, 0)
        lab = fcluster(linkage(squareform(Dm, checks=False), "average"), 0.5, "distance") if N > 2 else np.ones(N, int)
        tr = self.tr; locks = {f"{a}|{b}|{t}": v[0] / max(1, v[1]) for (a, b, t), v in self.lock_sum.items()}
        return dict(ids=self.ids, synthetic=self.synthetic, case_of=self.case_of, kind=self.kind, cfg=self.cfg, steady_tick=self.steady_tick, ticks=self.tick_no, steady=self.steady_tick is not None, sample_start=self.sample_start,
                    co=co.astype(np.float32), pos_mean=pos, gate_frac=gate, s_mean=ts, labels=[int(x) for x in lab], drift_mean=(self.drift_sum / n),
                    has_anchor=[bool(x) for x in self.has_anchor[:N]], anchor=self.anchor[:N], levy_total=float(self.led.total_weight), transcriber=dict(n=len(tr.chronicles), critical=len(tr.anonymous_log)),
                    sponge=dict(inflow={k: float(v) for k, v in self.sponge.inflow.items()}, spill={k: float(v) for k, v in self.sponge.spill.items()}, sat={k: int(v) for k, v in self.sponge.sat.items()}),
                    edge_lock=locks, charges=M["charges"] if M else {}, resolved={f"{a}|{b}": v for (a, b), v in (M["resolved"] if M else {}).items()},
                    chron_top=[(self.ids[a], self.ids[b], float(self.Cw[a, b])) for a, b in zip(*np.unravel_index(np.argsort(-np.triu(self.Cw, 1), axis=None)[:15], self.Cw.shape))],
                    iso_events=len(self.iso_log), pop_log=self.pop_log, tele=self.tele[::5], final_P=self.P.copy(), H_final=float(self.H), frust_final=float(self.frust_level))
