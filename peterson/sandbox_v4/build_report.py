#!/usr/bin/env python3
import json, sys, subprocess, pathlib, collections, markdown
H = pathlib.Path("/workspace/oroboro-research/peterson_sandbox"); sys.path.insert(0, str(H)); sys.path.insert(0, "/workspace/oroboro-research/state_summary/peterson_pass")
import nodes_p as NP
from sandbox import V0, R0, DROPPED
AN = json.load(open(H / "sandbox_analysis.json")); RC = json.load(open(H / "sandbox_recursion.json")); D = json.load(open(H / "sandbox_runs.json"))
byid = {v["id"]: v for v in V0}; ids = AN["ids"]
LABEL = {NP.J: "Justia (Cal. Sup. Ct. 2020 opinion)", NP.CSC: "Cal. Sup. Ct. opinion PDF", NP.ORD: "Hill Order 4/27/26 (DA-hosted PDF)", NP.EX1: "Exh. 1 Doubilet decl. (advocacy-hosted)", NP.EX3: "Exh. 3 Feagin decl. (advocacy-hosted)",
         NP.FS: "Stanislaus DA fact sheet", NP.DAPR: "Stanislaus DA release 5/12/26", NP.LAIP: "LA Innocence Project release", NP.LAT26: "LA Times 4/29/26", NP.LAT25: "LA Times 7/9/25", NP.CBS12: "CBS: Peterson tapes",
         NP.CBS16: "CBS: Amber grills Scott", NP.CNN: "CNN 8/11/04", NP.E195D: "P-195D transcript (advocacy-hosted)", NP.PWC: "Frey timeline (advocacy-hosted)", NP.FREYTR: "Frey testimony (advocacy-hosted)",
         NP.PET15: "2015 habeas petition (advocacy-hosted)", NP.APPEAL: "appeal info (defense-side)", NP.MODBEE: "Modesto Bee prelim", NP.BRUCE: "boat seller testimony (advocacy-hosted)", NP.CNNPRE: "CNN 11/6/03",
         NP.PWCBOAT: "boat page (advocacy)", NP.PEXH: "People's exhibit list (advocacy)", NP.SBOAT: "scotts-boat (defense-side)", NP.PWCPICK: "pickup page (advocacy)", NP.PWCCOV: "boat-cover page (advocacy)",
         NP.PWCPRE: "prelim timeline (advocacy)", NP.BLOG: "advocacy blog", NP.PWCARR: "arrest page (advocacy)", NP.CARDOC: "vehicle list (advocacy-hosted)", NP.RECNET: "AP via Record 10/26/04", "https://www.openstreetmap.org/copyright": "OpenStreetMap"}
def srcs(v): return "; ".join(f"[{LABEL.get(u, u[:45])}]({u})" for u in v["src"])
def short(t, k=200): t = t.replace("|", "/").replace("\n", " "); return t if len(t) <= k else t[:k - 1] + "…"
def ln(xs): return ", ".join(f"`{x}`" for x in xs)
basis = collections.defaultdict(list)
for r in R0: basis["~".join(sorted((r["a"], r["b"])))].append((r["type"], r["basis"]))
def cb(k): return "; ".join(b for t, b in basis[k] if t == "stated_contradict")
core_of = {m: c["core"] for c in AN["clusters"] for m in c["members"]}
main = [k for k in D if k.startswith("main|")]; L = AN["locks"]; W1 = RC["depth1"][0]; W2 = RC["depth1"][1]
fr = L["contradict_sometimes_frustrated"]; persist = sorted(set(W1["whole_frustrated_contradictions"]) & set(W1["recombined_frustrated_contradictions"]))
n_rel = collections.Counter(r["type"] for r in R0); pairs = len(basis)
dis = [k for k in AN["knots"] if k["n_contradict"]]
F = AN["fired"]; FV = AN["fired_variants"]
md = []; a = md.append
a(f'''<div class="titlepage"><p class="kicker">Oroboro · sandbox run · 28 November 2026</p><h1 class="title">The Peterson record as a sandbox: what sticks, locks, drifts and stays frustrated</h1>
<p class="subtitle">Every public variable thrown in together, with no forced order and no claim-versus-counter-claim framing. All of Caitlyn Randels' Oroboro systems update together on one shared state every tick, until the system settles into a fixed point or a limit cycle.</p>
<p class="meta">Prepared for Caitlyn Randels · task PW-28 redo (t118u) · box time Nov 28, 2026 (America/Denver)</p>
<div class="status"><b>Status.</b> Speculative modeling only. <b>This makes no conclusion about guilt or innocence, and it names no hypothesis as true.</b> Judge Elizabeth M. Hill's April 27, 2026 denial of the 2025 habeas petition (all 14 claims) <b>is not a finding of guilt</b>. It is a ruling that the petition did not state grounds for relief, and the sandbox carries it only as one more public variable. Every variable has a public URL. Nothing was invented, and unconfirmed items keep their flags. <b>The earlier path-trace, 3-D topography and GitHub-repo work was stopped as instructed. No repository was created, and nothing was pushed or sent.</b></div></div>''')
a(f'''## Contents {{.notoc}}
0. What was run
1. What sticks together
2. What locks
3. What drifts
4. Residual contradictions
5. Surviving hypothesis classes
6. Observable-equivalence status
7. Which systems fired
8. Limits and glue
A. Variable register with sources · B. Relation rules · C. Files''')
a(f'''## 0. What was run {{.pb}}
**Method, following the Grok share.** The record goes into the sandbox as free variables. The full concurrent pipeline runs on them, and the report covers only what sticks, locks, drifts or stays contradictory under recombination and delta reconciliation.

**Variables: {len(V0)}.** 84 sourced nodes come from the earlier pass. Each has a short excerpt checked against a saved copy of its source (83 of 83 quotes verified). Twelve new variables come from the 2020 California Supreme Court opinion, quoted and checked (12 of 12): the Dec 23 golf plan, the Dec 23 evening phone call, the dog seen at 10:18 am, the 12:54 pm marina receipt, the dry jacket, the voice messages (two left, one found), Dec 24 timing, the washer, the "late time to be fishing" remark, Frey first-date/Dec 6 timing, duct tape on the remains, and the anthropologist's three-to-six-months estimate. Six place variables are added for the Berkeley Marina, Brooks Island, Point Isabel, the Albany Bulb, the warehouse and the house. The old domain and role tags (trial/claim/disposition, record/challenge) **never enter the pipeline**. They are kept only to describe results afterwards.

**Relations: {len(R0)} over {pairs} variable pairs, all generated, none hand-picked.** The counts by type are: shared object {n_rel['shared_object']}, shared window {n_rel['shared_window']}, shared place {n_rel['shared_place']}, shared source {n_rel['shared_source']}, shared filing {n_rel['shared_filing']}, stated support {n_rel['stated_support']} and stated contradiction {n_rel['stated_contradict']}. The rules are in Appendix B. Every relation is labelled *structural*. Only "stated" relations carry polarity, and only when a source itself says two items corroborate or dispute each other. Two older support edges marked "derived" were dropped.

**Concurrent, synchronous update.** There is one shared state S<sub>t</sub>: Levy weights, Oasis gates, clusters, mesh repairs, AdaptOrDie seats, damper pressure, the relay's isolated part and the Levy EMA. Every tick, every system reads S<sub>t</sub> and writes its share of S<sub>t+1</sub>, and the whole state is committed at once. No system sees another system's output from the same tick, so there is no chain order.

| system | what it does each tick | code |
|---|---|---|
| Genesis (origin ledger) | mirrors every variable to the root tag; closure check on the Nexus | `oro_native.Genesis` (hers) |
| Nexus register / archive / telemeter / recombine | registers each variable and the state; telemeters each tick; recombines variables into clusters | `oro_native.Nexus` (hers); recombine = Louvain communities on Levy-weighted relations (**glue**) |
| Dictator → Transcriber → Levy | streams the tick's gate transitions as events, chronicles them and levies them (detach 7, colonize 14, exit 4, fail 2, clear 1) | `oro_native.Dictator/Transcriber/LevyLedger` + `oroboro-core.js` OroboroPipeline (hers) |
| Oasis salience gate (0.65) | commit, buffer or recycle each variable; threshold raised by homeostasis rest-bump and damper pressure | `oro_native.make_env` + her score weights; features mapped from mesh/Levy state (**glue**) |
| PrinciplesGate | AcceptHumanPain clamp (>0.99→0.9), RerouteFrustration (>0.6), veto when H<0.3 | `oro_native.PrinciplesGate` (hers, port of sky-ari-ai C#; that repo's key was not opened) |
| AdaptOrDie | a variable recycled twice running on a frustrated seat is re-seated onto its locked bonds | port of her `Part.step` rule (≥2 fails & frustrated) |
| NaCl polarity mesh | BFS charge from Genesis; support = two-hop same-charge bond, contradiction = direct bond; lock vs frustrated | `oro_mesh.PolarityMesh` (from her `nacl_polarity_mesh.py`) |
| delta reconciliation | (a) relay: parts vs whole delta, most-drifted part isolated and cut off next tick, rest recombined; (b) flip all charges and re-stabilize every tick | `oroboro-core.js` RelationalSim (hers); `PolarityMesh.inversion_holds` (hers) |
| damper / homeostasis | damped pressure from load spike and Levy spike (α 0.35, gain 0.08) feeds the Oasis threshold | `make_env` + her params |
| sponge | holds the buffered variables each tick | `SpongeCompartment` (hers, deterministic membrane) |
| dream-catcher self-repairing niche | heat per cluster in the melt window (0.15–0.85) can mark a frustrated bond repaired (0.08) or rebuild it (0.04), using her U() hash | port of `oro_native._adapt_niche` |
| recursive loop | isolate each cluster, reduce it to its own relations, process with the full sandbox, reconcile against the whole, recombine (section 6) | `recurse.py` (driver glue over the same systems) |
| smart magnets | **not represented**: her magnet edges exist only in the plumbing/extraction mode of the metastasis model, and claims have no extraction analogue | — |
| slime-chunk spatial partitioning | **not represented**: no implementation found in the local copies of her repos | — |

**Runs.** There were {AN['n_runs']} full sandbox runs. The main set used seeds 0–9 × three starts, 30 runs: cold-uniform (equal weights, nothing pre-gated), cold-random (seeded random weights) and warm (the final state of the seed-0 cold run). A seed sets the order in which variables and relations are presented. That changes the BFS charge tree, the Louvain visiting order and the niche hash. Three sensitivity variants ran 10 seeds each: a polarity-only mesh (only stated relations in the mesh), the dream-catcher niche turned off, and chronological novelty (the record's entry order fed to Oasis; the main runs use neutral novelty, so no order is forced). The recursive loop added {len(W1['parts']) * 2} part runs plus {len(RC['depth2'])} depth-2 runs. The cap was 500 ticks; every run stopped well before it ({AN['ticks_range'][0]}–{AN['ticks_range'][1]} ticks).

**Convergence.** Results by start: {"; ".join(f"{k} ×{v}" for k, v in AN['convergence'].items())}.''')
a("![Sandbox mesh](figs/fig1_cluster_mesh.png)\n\n*Figure 1. Cluster and mesh figure. Colour shows emergent clusters. Grey lines are structural relations, green lines are stated support, blue dashed lines are contradictions that lock, and red lines are frustrated bonds.*")
rows = ["| cluster | size | shared tokens (emergent) | members | min / mean co-clustering |", "|---|---|---|---|---|"]
for c in AN["clusters"]: rows.append(f"| {c['core']} | {c['size']} | {c['tokens']} | {ln(c['members'])} | {c['min_cocluster']:.2f} / {c['mean_cocluster']:.2f} |")
a(f'''## 1. What sticks together {{.pb}}
These clusters are the Nexus recombine output, kept only where two variables landed in the same cluster in **at least 90% of the 30 main runs**. With no recombine step, everything piles into one clump. An earlier label-propagation trial did exactly that, collapsing about 100 of the 102 variables into one cluster. Even in the final runs, the relation graph forms a single connected web.

{chr(10).join(rows)}

**Unattached** (no partner at ≥90%): {ln(AN['singletons'])}. `X.galloway` has no generated relation (its text names no shared object, place or date). `T.boat_search`, `T.no_forced`, `V.truck` and `X.home_timing` move between clusters (section 3).

**How the clusters read in hub terms:**
- **Cluster 0** is the boat, anchor, cement, cover and tarp lattice. Trial-record items, the 2025 Claim 12 and the Order's Claim 12 ruling all share the same objects, so they bond into one niche.
- **Cluster 1** is the Frey phone and recording strand. It also pulls in the Dec 23 evening call and the voice-message variable through the shared "phone" object and the same December/January windows.
- **Cluster 2** is the vehicles-and-movement strand: the Dec 24 truck, the January marina trips in different vehicles, the April car purchase, and the Dec 24 timing variables (golf plan, receipt, washer, jacket).
- **Clusters 3 and 6** are the Bay strand. Cluster 3 holds hydrology and remains (Cheng, Feagin 2015/2025, Cheng's declaration, Point Isabel, the Albany Bulb, duct tape). Cluster 6 holds the marina, Brooks Island and the dog-scent items.
- **Clusters 4 and 7** are the fetal-age strand, split in two. Cluster 4 holds the procedural layer (2015 petition, 2020 ruling, Jeanty, the Order's Claim 1/2 rulings). Cluster 7 is the tight triangle `T.devore`–`P.doubilet`–`P.devore_leaf`.
- **Cluster 5** is the third-party and disposition strand: the burglary theory at trial and in 2025, the 2025 petition, the Order, the DA and LAIP statements, and the open appeal item.

**Sensitivity of the partition.** The Rand index of each run against the consensus is: {"; ".join(f"{k} mean {v['mean']:.3f} (min {v['min']:.3f})" for k, v in AN['sensitivity'].items())}. The clusters are stable across seeds, starts and all three variants.

![Co-clustering](figs/fig2_cocluster.png)

*Figure 2. Co-clustering matrix across the 30 main runs, ordered by cluster.*''')
a(f'''## 2. What locks {{.pb}}
A lock is a bond whose two ends carry opposite charge under her BFS-from-Genesis rule. Overall, **{L['total_locked_frac'] * 100:.1f}%** of mesh relations end locked when averaged over the main runs. That covers {L['agree_total']} agreement-type pair bonds and 27 contradiction bonds.

**Stated contradictions that lock in all 30 main runs (stable opposite-charge bonds), 8 of 27:**

| bond | what the source states |
|---|---|
''' + "\n".join(f"| `{k.replace('~', '` ↔ `')}` | {short(cb(k), 160)} |" for k in L["contradict_always_locked"]) + f'''

In hub terms, these disputes are **absorbed**. The two sides sit on opposite faces with no odd loop running through them, so the mesh holds them apart without strain. That still leaves them disputed, and it says nothing about which side is right.

**Stated support:** {len(L['support_always_locked'])} of {L['support_pairs']} support pairs lock in every run. The 6 that don't are on the two odd loops in section 4, or next to them. They include `T.cement`→`T.cement_workbench` and the partial `T.cheng`↔`P.feagin15` agreement.''')
dr = AN["drift"]
a(f'''## 3. What drifts {{.pb}}
- **The loop itself.** Every cold start ends in a **period-2 limit cycle** (10/10 cold-uniform, 10/10 cold-random) within {min(D[k]['ticks'] for k in main if 'cold' in k)}–{max(D[k]['ticks'] for k in main if 'cold' in k)} ticks. The relay's delta reconciliation drives the cycle. It isolates the most-drifted part, which cuts that part's Levy links, and the next tick recombines it, so the system swings between two states. Every warm start reaches a **fixed point in 4 ticks**. The record has no single attractor that every start finds. Where the system settles depends on how it is started, as in the earlier passes.
- **Oasis gate.** Almost nothing commits. Main runs end with 1–3 commits, 99–101 variables buffered in the sponge, and 0 recycled. The 0.65 threshold is high compared with what the record's structure supplies. Mostly that structure is source count plus lock fraction, since nothing in the record is numeric. Under chronological novelty, 12–15 variables commit. These are mostly the 2025–26 petition, Order and party statements, because novelty rewards late entry. **So what commits depends on whether the record's time order is fed in.** That is a property of the gate, not of the evidence.
- **Variables that oscillate between gates inside the cycle:** {", ".join(f"`{k}` ({v} runs)" for k, v in dr['gate_oscillating'].items())}. **Commits across runs:** {", ".join(f"`{k}` {v}/30" for k, v in dr['commits'].items())}.
- **Variables that move between clusters** (best partner below 90%): {", ".join(f"`{w['id']}` (best {w['best_partner']} {w['freq']:.2f})" for w in dr['weak_members'])}.
- **Seed-sensitive structure.** Cold-random starts sometimes split the Frey strand away from the record lattice, and chronological novelty sometimes merges clusters 4 and 7. The minimum Rand index is 0.85.
- **The dream-catcher niche** repaired {F['niche_repair']} frustrated bonds over the 30 main runs and rebuilt none. Which bond it repairs depends on the seed. That is drift in what gets masked, not drift in the evidence.

![Tick traces](figs/fig4_ticks.png)

*Figure 4. Commit and recycle counts, clusters, damper pressure and delta-isolation events by tick, for two cold starts and one warm start.*''')
rows = ["| contradiction | frustrated in main runs | masked by niche repair | source basis |", "|---|---|---|---|"]
for k, v in sorted(fr.items(), key=lambda kv: -kv[1]["frustrated_runs"]): rows.append(f"| `{k.replace('~', '` ↔ `')}` | {v['frustrated_runs']}/30 | {v['repaired_runs']} | {short(cb(k), 120)} |")
a(f'''## 4. Residual contradictions {{.pb}}
A residual contradiction is a frustrated bond that is still frustrated after recombination and delta reconciliation. The flip-and-re-stabilize test ("invert and restabilize") held on **every** tick of every run (`inversion_holds` = true). So inverting the charges reproduces exactly the same locks and the same frustration. Delta reconciliation **re-derives** the contradictions every tick and never resolves them.

**(a) The two irreducible odd loops** show up under the polarity-only mesh, which uses only what sources say:
1. **The cement triangle.** `T.cement` is said to match `T.cement_trailer` (Order pp. 46–47) and to be consistent with `T.cement_workbench` (Order p. 113 / DA fact sheet), but the two descriptions name different sources. Support + support + contradiction is an odd loop. It is frustrated in 10/10 polarity-only runs: on the contradiction bond in 6 runs, and on the `T.cement`→workbench support bond in 4.
2. **The Cheng / Feagin-2015 partial agreement.** The Order says one of Feagin's three 2015 scenarios was "at least marginally consistent" with Cheng, while also reporting Feagin calling parts of Cheng's testimony unreliable. Support and contradiction on the same pair is an odd loop. It is frustrated in 8/10 runs, and the dream-catcher repaired (masked) it in the other 2.

**(b) The full sandbox mesh.** Stated contradictions here also sit inside the shared-object, place and window web, and **19 of the 27 are frustrated** in 27–30 of the 30 runs. In hub terms, the opposed variables stick together structurally (same boat, same marina, same week, same fetal-age question) while a source says they disagree. That strain can't be relieved by recharging:

{chr(10).join(rows)}

**(c) What survives the recursive loop.** {len(persist)} contradictions stay frustrated both in the whole run and in the recombined parts: {ln(k.split("|")[0].replace("~", " ↔ ") for k in persist)}. The parts lose 14 of the whole run's frustrations. Some cross between clusters, and others lose the odd loop that ran through another cluster. The parts also add 2 that were locked in the whole: `T.cement_trailer ↔ T.cement_workbench` (the cement triangle again) and `P.hab2015_ruling ↔ P.jeanty`.''')
a("![Knots and faces](figs/fig3_knots_faces.png)\n\n*Figure 3. Dispute knots made only of stated relations, run through her PolarityMesh. Face α and face β are bookkeeping, not truth values.*")
krow = ["| knot | size | stated contradictions | balanced? | face α | face β | role tags α / β (reporting only) |", "|---|---|---|---|---|---|---|"]
for i, k in enumerate(dis):
    ra = collections.Counter(k["roles"][x] for x in k["face_plus"]); rb = collections.Counter(k["roles"][x] for x in k["face_minus"])
    krow.append(f"| K{i + 1} | {len(k['members'])} | {k['n_contradict']} | {'yes, two faces' if k['balanced'] else 'no, frustrated: ' + ', '.join(f'{x[0]}–{x[1]}'.replace('m:', '') for x in k['frustrated'])} | {ln(k['face_plus'])} | {ln(k['face_minus'])} | {dict(ra)} / {dict(rb)} |")
a(f'''## 5. Surviving hypothesis classes {{.pb}}
**How classes are defined here.** In the mesh, the structural relations (shared object, place, time, source) carry **no sign**. They decide what sticks together, but they can't put two variables on opposite sides. Only stated support (same face) and stated contradiction (opposite face) do that. So the structural classes of how the observables can cohere are the consistent face assignments of the **signed knots**: the connected pieces of stated relations, each run through her PolarityMesh.

{chr(10).join(krow)}

**What survives:**
- There are **7 signed knots** that contain a contradiction. **5 are balanced.** Each splits into exactly two internally consistent faces (K3–K7: the cover/tarp knot, boat stability vs. the excluded video, finances, April conduct vs. its explanation, and the trailer residue).
- **2 are frustrated.** No assignment satisfies every stated relation in K1 (the record/Order/Frey/burglary/cement knot, broken by the cement triangle) or in K2 (the fetal-age, hydrology and dog-scent knot, broken by the Cheng/Feagin-2015 partial agreement). If the single frustrated bond is set aside, each also splits into two faces.
- **The knots are independent.** No stated relation links one knot to another. The neutral structure doesn't choose between faces either, because both faces of almost every knot sit in the same emergent clusters (section 1). So the faces don't combine into one dominant class. The sandbox leaves **2<sup>5</sup> = 32** consistent combinations across the balanced knots, or 2<sup>7</sup> = 128 if the two frustrated bonds are set aside. The structure leaves all of them equally open.
- **What the faces mean.** They line up closely with the old role tags: trial-record and Order statements mostly on one face, petition declarations and defense-side items on the other (last column, reporting only). That is the adversarial shape of the record itself showing up through the sources' own stated disagreements. **It is not a hypothesis about what happened, and neither face is named true.** On the scientific strands (K2), the sandbox reports that the 2025 declarations sit on the same face as the 2015 declarations. The Order's "reiterates" characterization supports that, and it is structure, not merit.
- **The procedural layer.** The Order and the 2020 ruling sit on the opposite face from the declarations in K2 and from the 2025 petition in K1. That records the denial as a public variable. As stated above, **a habeas denial is not a finding of guilt.**''')
a(f'''## 6. Observable-equivalence status {{.pb}}
**The test from the method.** Reduce the record into its emergent parts, process each part independently with the full sandbox, recombine, and ask whether the recombined observables match the whole record processed together. The observables compared are each variable's final Oasis gate, each mesh bond's lock or frustration, and the commit count.

**Result: not equivalent.** The reduced model does **not** reproduce the full set of public observables. The record has hidden cross-dependencies between its emergent parts.

| observable | whole (seed 0 cold) | recombined parts | whole (seed 3 cold-random) | recombined |
|---|---|---|---|---|
| gate agreement | — | {W1['gate_agreement'] * 100:.1f}% ({len(W1['gate_diff'])} variables differ) | — | {W2['gate_agreement'] * 100:.1f}% ({len(W2['gate_diff'])} differ) |
| mesh bonds kept | {W1['relations_whole']} | {W1['relations_recombined']} ({W1['lost_relations']} cross-part bonds lost) | {W2['relations_whole']} | {W2['relations_recombined']} |
| stated contradictions kept | 27 | {27 - len(W1['lost_contradictions'])} | 27 | {27 - len(W2['lost_contradictions'])} |
| frustrated contradictions | {len(W1['whole_frustrated_contradictions'])} | {len(W1['recombined_frustrated_contradictions'])} | {len(W2['whole_frustrated_contradictions'])} | {len(W2['recombined_frustrated_contradictions'])} |
| commits | {W1['commits_whole']} | {W1['commits_recombined']} | {W2['commits_whole']} | {W2['commits_recombined']} |

**Lost in the reduced model:**
- the {W1['lost_relations']} bonds that cross clusters;
- 8 stated contradictions that span parts: {ln(k.split('|')[0] for k in W1['lost_contradictions'])};
- 14 frustrations that existed only because an odd loop ran through another part (for example `T.cheng ↔ P.feagin`, `T.devore ↔ P.doubilet`, `T.dog_marina ↔ T.dog_defense`).

**Added in the reduced model:**
- 2 frustrations not present in the whole: the cement triangle and `P.hab2015_ruling ↔ P.jeanty`;
- {len(W1['lock_flips'])} bonds that change lock state;
- gate changes in {ln(W1['gate_diff'])} (seed 0).

**The recursive loop at depth 2.** The full sandbox on each part splits it again ({", ".join(f"{p['size']}→{p['sub_clusters']}" for p in W1['parts'] if p['size'] > 2)}). The depth-2 runs split again too. Louvain always finds sub-communities, so the recursion has no natural leaf. Only the clusters at the 90% consensus level count as emergent parts. The splits below that are reported but not treated as findings.

**Hub reading.** The record behaves as one coupled whole. It can be partitioned for reading, but not for processing. Recombining the independently processed parts drops exactly the cross-strand strain that makes the main contradictions frustrated in the whole.''')
frows = ["| system | fired? | count over 30 main runs | notes |", "|---|---|---|---|"]
def fz(k): return F.get(k, 0)
frows += [f"| Genesis mirror / closure | yes | {fz('genesis_mirror')} ticks closed | every variable mirrored to the root tag |",
          f"| Nexus register / telemeter | yes | {fz('nexus_register')} / {fz('nexus_telemeter')} | recombine every tick (Louvain glue) |",
          f"| Dictator → Transcriber | yes | {fz('dictator_entries')} entries; {fz('transcriber_critical')} relay-critical lines | |",
          f"| Levy | yes | non-zero pulse on {fz('levy_pulse_nonzero')} ticks | |",
          f"| Oasis gate | yes | commit {fz('oasis_commit')}, buffer {fz('oasis_buffer')}, recycle {fz('oasis_recycle')} (gate-ticks) | almost everything buffers |",
          f"| PrinciplesGate clamp (>0.99) | **never** | {fz('pg_clamp')} | no score exceeds 0.99 |",
          f"| PrinciplesGate RerouteFrustration (>0.6) | **never** | {fz('pg_reroute')} | frustration level about 0.045, far below 0.6 |",
          f"| PrinciplesGate veto (H<0.3) | **never** | {fz('pg_veto')} | load never above 56 commits |",
          f"| AdaptOrDie | **never in main runs** | {fz('adapt_or_die')} | fired {FV['chrono_novelty'].get('adapt_or_die', 0)} times in the chronological-novelty variant, where variables do recycle |",
          f"| NaCl mesh lock / frustration | yes | frustrated bonds on every tick | |",
          f"| delta reconciliation: relay isolate | yes | {fz('delta_isolate')} isolations ({fz('relay_incoherent')} incoherent ticks) | drives the period-2 cycle |",
          f"| delta reconciliation: invert + restabilize | yes | held on {fz('mesh_inversion_ok')}/{fz('genesis_mirror')} ticks | re-derives, never resolves |",
          f"| damper | yes | pressure rose on {fz('damper_pressure_up')} ticks | from Levy spikes only |",
          f"| homeostasis rest-bump (load >40) | **never** | {fz('homeostasis_rest_bump')} | commits stay ≤ 3 |",
          f"| sponge | yes | {fz('sponge_absorb')} absorptions | holds the buffered record |",
          f"| dream-catcher niche repair / rebuild | repair yes, rebuild **never** (main) | {fz('niche_repair')} / {fz('niche_rebuild')} | rebuild fired once in the chronological variant; repairs mask, they don't resolve |",
          "| recursive loop | yes | 26 part runs + 20 depth-2 runs | section 6 |",
          "| smart magnets | **not represented** | — | no claim analogue (extraction-mode only) |",
          "| slime-chunk partitioning | **not represented** | — | no implementation found locally |"]
a("## 7. Which systems fired {.pb}\n" + "\n".join(frows))
a(f'''## 8. Limits and glue
- **Glue (labelled):**
  - the Oasis features: tension = stated-opposition share + unlocked share; coherence = source count + lock fraction; resonance = Levy weight; novelty neutral (main runs);
  - Levy event kinds as gate transitions;
  - Louvain as the Nexus recombine;
  - lexicon-based relation extraction;
  - weights of 0.2 per structural relation and 1.0 for stated support;
  - the ≥90% consensus rule.

  Her code runs unchanged; these mappings are mine.
- **The relation lexicon is literal.** It catches tokens, not meaning. Some ties are coincidental (for example "1984" once linked the fetal-age equations to a car's model year; that was removed). Dense tokens and URLs above the 30% cut carry no edge. `X.galloway` gets no relation at all.
- **No case numbers are simulated.** Caitlyn's materials contain no tide, biometry or phone-record data, so the sandbox works on text variables and their stated relations. It can show where the record strains. It can't test whether any account of the physical events is right.
- **Sources.** The Order and the exhibits are OCR'd, and the page cites come from the OCR. Advocacy-hosted copies are flagged in Appendix A. Flags carried from before still stand:
  - the boat make appears only in advocacy-hosted material;
  - "more than 300 recorded calls" (media) vs about three dozen on the exhibit chart;
  - the tarp count (one tarp vs cover + tarp);
  - the cement source (trailer vs workbench);
  - DeVore's 1984 equations are a petition claim;
  - no public confirmation of an appeal filed after Apr 27, 2026.
- **Constraints kept.** The sky-ari-ai key file was not opened. No family names appear. No hockey video was used. Nothing was pushed or sent. The earlier path-trace, 3-D and repo work stayed stopped.''')
rows = ["| id | variable (neutral paraphrase) | sources | cluster | final gate (s0) | flag |", "|---|---|---|---|---|---|"]
g0 = D["main|cold_uniform|s0"]["final"]["gate"]; GN = {2: "commit", 1: "buffer", 0: "recycle"}
for v in V0: rows.append(f"| `{v['id']}` | {short(v['text'], 230)} | {srcs(v)} | {core_of.get(v['id'], '—')} | {GN.get(g0[v['id']], '—')} | {short(v.get('note') or '', 110)} |")
a("## A. Variable register with sources {.pb}\n" + "\n".join(rows))
dd = [f"`{k[1]}` ({v} variables)" for k, v in DROPPED.items() if k[0] in ("shared_object", "shared_place", "shared_window")]
ds = [f"[{LABEL.get(k[1], k[1][:40])}]({k[1]}) ({v})" for k, v in DROPPED.items() if k[0] == "shared_source" and isinstance(v, int) and v > 10]
a(f'''## B. Relation rules
- **shared_object / shared_place:** the same lexicon token (`relations.py`, OBJ/PLACE) appears in both variables' text or quote. Tokens present in more than 30% of variables are dropped as non-discriminating{": " + ", ".join(dd) if dd else " (none were)"}.
- **shared_window:** both variables' text names a date in the same event window: Nov 1–Dec 19 2002; Dec 20–25; Dec 26–31; Jan–Feb 2003; Mar–Dec 2003; 2004; 2005–2020; 2021–2026. Dates are parsed from the text, not from entry order.
- **shared_source:** both variables list the same URL, counted only for URLs listed by 2–10 variables. Dropped as too dense: {", ".join(ds)}.
- **shared_filing:** the Order or the opinion states that one item was filed with, or is contained in, the other.
- **stated_support / stated_contradict:** a source itself states that the two corroborate or dispute each other. Bases are quoted in `peterson_pass/edges_p.py`. Edges whose basis was "derived" were dropped (`T.defense_ga`–`P.doubilet`, `T.defense_ga`–`P.jeanty`). No hand-picked "same lever" edges were used.''')
a(f'''## C. Files
All files are under `/workspace/oroboro-research/peterson_sandbox/`:
- `Oroboro_Peterson_Sandbox_2026-11-28.pdf`, `.md`, `.html`
- `sandbox.py` (the concurrent engine), `relations.py`, `added_nodes.py`, `verify_added.py`, `runs.py`, `analyze.py`, `recurse.py`, `make_figs.py`, `build_report.py`
- `sandbox_runs.json` (all {AN['n_runs']} runs with tick histories), `sandbox_analysis.json`, `sandbox_recursion.json`
- `figs/fig1_cluster_mesh.png`, `fig2_cocluster.png`, `fig3_knots_faces.png`, `fig4_ticks.png`
- `grok_share_method.md`

The sources reused from `../state_summary/peterson_pass/` are `nodes_p.py`, `edges_p.py` and `sources/`.''')
text = "\n\n".join(md); (H / "Oroboro_Peterson_Sandbox_2026-11-28.md").write_text(text)
body = markdown.markdown(text, extensions=["tables", "md_in_html", "attr_list", "sane_lists"]).replace('<h2 id="contents">', '<h2 class="notoc" id="contents">')
css = pathlib.Path("/workspace/oroboro-research/state_summary/style.css").read_text()
html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Oroboro sandbox: Peterson record, 2026-11-28</title><meta name="author" content="Caitlyn Randels"><style>{css}\n{(H / "sandbox.css").read_text()}</style><base href="file://{H}/"></head><body>{body}</body></html>'
(H / "Oroboro_Peterson_Sandbox_2026-11-28.html").write_text(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(H / "Oroboro_Peterson_Sandbox_2026-11-28.pdf"), "file://" + str(H / "Oroboro_Peterson_Sandbox_2026-11-28.html")], check=True, capture_output=True)
print("built", len(text))
