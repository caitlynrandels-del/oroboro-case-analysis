#!/usr/bin/env python3
import json, sys, subprocess, pathlib, re, markdown
H = pathlib.Path("/workspace/oroboro-research/state_summary"); PP = H / "peterson_pass"; sys.path.insert(0, str(PP))
import nodes_p as NP, edges_p as EP, overlay_p as OV
sys.path.insert(0, str(H)); import addendum3d as AD
R1 = json.load(open(PP / "peterson_pass_result.json")); R2 = json.load(open(PP / "peterson_pass2_result.json")); CMP = json.load(open(PP / "pass_comparison.json"))
A = R1["A_primary"]; W = R2["P2_A_overlay_warm"]; C = R2["P2_A_overlay_cold"]; cw = CMP["P2_A_overlay_warm"]; cc = CMP["P2_A_overlay_cold"]
MEAS = json.load(open(PP / "maps/overlay_measurements.json")); GEO = json.load(open(PP / "maps/geo_measurements.json"))
def g3(r): return {k: sum(1 for n in r["nodes"] if n["gate"] == k) for k in ("commit", "buffer", "recycle")}
def maxp(r): return max(h["pressure"] for h in r["history"])
LABEL = {NP.J: "Justia (Cal. Sup. Ct. 2020)", NP.CSC: "Cal. Sup. Ct. PDF", NP.ORD: "Hill Order (DA-hosted PDF)", NP.EX1: "Exh. 1 Doubilet", NP.EX3: "Exh. 3 Feagin", NP.FS: "DA fact sheet", NP.DAPR: "DA press release", NP.LAIP: "LAIP release",
         NP.LAT26: "LA Times 4/29/26", NP.LAT25: "LA Times 7/9/25", NP.CBS12: "CBS Peterson tapes", NP.CBS16: "CBS Amber grills", NP.CNN: "CNN 8/11/04", NP.E195D: "P-195D (advocacy-hosted)", NP.PWC: "Frey timeline (advocacy-hosted)",
         NP.FREYTR: "Frey transcript (advocacy-hosted)", NP.PET15: "2015 petition (advocacy-hosted)", NP.APPEAL: "appeal info (defense-side)", NP.MODBEE: "Modesto Bee prelim", NP.BRUCE: "Bruce Peterson transcript (advocacy-hosted)", NP.CNNPRE: "CNN 11/6/03",
         NP.PWCBOAT: "boat page (advocacy)", NP.PEXH: "People's exhibit list (advocacy)", NP.SBOAT: "scotts-boat (defense-side)", NP.PWCPICK: "pickup page (advocacy)", NP.PWCCOV: "boat-cover page (advocacy)", NP.PWCPRE: "prelim timeline (advocacy)",
         NP.BLOG: "advocacy blog", NP.PWCARR: "arrest page (advocacy)", NP.CARDOC: "Court TV list (advocacy-hosted)", NP.RECNET: "AP via Record 10/26/04", OV.TIGER: "Census TIGER", OV.OSM: "OSM"}
def srcs(n): return "; ".join(f"[{LABEL.get(u, u[:40])}]({u})" for u in n["src"]) or "none"
def short(t, k=210): t = t.replace("|", "/").replace("\n", " "); return t if len(t) <= k else t[:k - 1] + "…"
ALL = NP.N + OV.N; byid = {n["id"]: n for n in ALL}; AB = dict(commit="C", buffer="B", recycle="R")
gate1 = {n["id"]: AB[n["gate"]] for n in A["nodes"]}; gate2 = {n["id"]: AB[n["gate"]] for n in W["nodes"]}
frust = [f for f in A["mesh"]["frustrated"]]
def nodetable(prefixes, cols=True):
    rows = ["| id | role | what the source says (neutral paraphrase) | short excerpt (verified) | sources | flag | gate p1→p2 |", "|---|---|---|---|---|---|---|"]
    for n in NP.N:
        if n["id"].split(".")[0] in prefixes:
            q = ("“" + n["quote"].replace("|", "/") + "”") if n["quote"] else "—"
            rows.append(f"| `{n['id']}` | {n['role']} | {short(n['text'], 330)} | {q if len(q) < 160 else q[:158] + '…”'} | {srcs(n)} | {short(n['note'], 120) if n['note'] else ''} | {gate1[n['id']]}→{gate2[n['id']]} |")
    return "\n".join(rows)
md = []
a = md.append
a(f'''<div class="titlepage"><p class="kicker">Oroboro · state summary · 28 November 2026</p><h1 class="title">Oroboro state summary and the Peterson claims, run through the hub</h1>
<p class="subtitle">Framework state, new results from this session, and a speculative structural mapping of the Scott Peterson claims (2004 trial evidence, 2015 and 2025 petitions, the April 27, 2026 Order) through Caitlyn Randels' own Oroboro code, in two passes with map and timeline overlays.</p>
<p class="meta">Prepared for Caitlyn Randels · task PW-28 · box time Nov 28, 2026 (America/Denver)</p>
<div class="status"><b>Status.</b> Speculative structural modeling only. <b>No conclusion about guilt or innocence</b> and no forensic or medical judgment is made or implied. Claims are processed as text nodes with short verified excerpts and public URLs; <b>no case numbers were simulated</b> (none exist in Caitlyn's materials), and no numeric weights are invented beyond labelled structural scores. Nothing was pushed to GitHub and nothing was sent to anyone.</div></div>''')
a('''## Contents {.notoc}
1. Verification findings (step 1)
2. (a) Framework state
3. (b) New insights from this session
4. (c) Peterson: what exists, method, public-source fact check
5. Evidence nodes: trial, Amber Frey phone evidence, vehicles / trailer / boat, tarp / boat cover
6. Post-conviction claims set against the trial evidence (claim vs counter-claim)
7. Pass 1: every hub component, the loop, frustrated edges, what never fired
8. Maps: geographic base map and hub structure map
9. Overlay stage: composite map, composite timeline, overlay anchors
10. Pass 2: overlaid composite through the full hub, and what changed
11. **3-D mesh pass: the NaCl polarity mesh as a rock-salt lattice** (what her code defines, 3-D build, comparison with passes 1 and 2)
12. Speculative structural reading, limits and open items
13. Appendix: node register with sources, output paths
''')
# ---------------- 1 verification
a("## 1. Verification findings (step 1) {.pb}")
a("**Result: no prior Oroboro-on-Peterson synthesis exists anywhere I could look.** The Peterson material in this document is new work from this run, built from public sources.")
a('''
| Place searched | Query | Result |
|---|---|---|
| Transcripts, own session (no `in`) | Scott Peterson / Laci / Doubilet / habeas / Oroboro | **Not found** ("no record of what was said to read") |
| Transcript of agent f5b9b565 (Oroboro Metastasis Sim Runner) | same terms | **Not found** (168 messages searched, no match) |
| Transcript of agent 7458cfac (Oroboro SEO Analyst) | same terms | **Not found** (8 messages searched, no match) |
| Box files `/workspace`, `/home/box` (rg, excluding browser profiles, venvs, node_modules, caches, this run's output) | "peterson" (case-insensitive) | **Not found** in her materials. One unrelated hit: an author surname inside `oroboro-datagrounded-sim/sources/pubmed_abstracts_efetch.xml` |
| Google Drive | "Peterson" | **Not found.** Two spreadsheets matched on a name only (a "Full Fall 24 Schedule" and "Fall 2025 Sub Assignments", owner "scheduler"); unrelated, not opened |
| GitHub `caitlynrandels-del`: repo list | all repos | 31 repos, all public, none a fork (list below) |
| GitHub code search | "Peterson Laci"; "Doubilet OR habeas OR fetal OR Conner" | **Not found** (0 results each; GitHub code search covers indexed default branches only) |
| `Oroboro-Unified-System` | read earlier in this run | Exists (created Nov 27, 2026 8:16 pm MT; 2026-11-28 03:16 UTC). Master index and synthesis; **no Peterson content**. It is public and contains personal information (a family member's name), flagged for Caitlyn |
| Appeal after the Apr 27, 2026 Order | public web | **Not confirmed**: LAIP said it would appeal and the DA said the team "vowed to challenge"; no filing found (node `O.appeal`) |
''')
repos = [("Oroboro","2026-07-26"),("ORB","2026-07-31"),("sky-ari-ai","2026-08-02"),("AegisMesh","2026-08-02"),("Orroboro-Wildfire-Sim-3D-Spatial-","2026-08-04"),("State-Engine-Interface","2026-08-04"),("SimulationEngine---Template---Stateful-Particle-Engine","2026-08-04"),("Meta-Thesis","2026-08-06"),("Track-Generator","2026-08-05"),("Oroboro_Auto","2026-08-06"),("oroboro-relay","2026-11-14"),("oroboro-launcher","2026-11-17"),("VisionRxGuesstimate","2026-11-17"),("colorado-water-rights-assistant","2026-11-17"),("oroboro-os","2026-11-18"),("metastatic-cascade-analysis","2026-11-25"),("caitlynrandels-del (profile)","2026-11-25"),("epilepsy-sim","2026-11-27"),("Oroboro-Unified-System","2026-11-28 UTC")]
a("<p class='small'>GitHub list (created, UTC date; the search returned 31 repos, 19 shown here that matter for this task; the remaining 12 are widget/game/projection repos from Aug 2026): " + "; ".join(f"{n} {d}" for n, d in repos) + ". Latest update dates seen: Oroboro 2026-11-28, epilepsy-sim 2026-11-27, metastatic-cascade-analysis 2026-11-27, Unified 2026-11-28.</p>")
a("**Not touched, by instruction:** the exposed key in `sky-ari-ai` (never opened or copied) and the other items you told me to keep out of this document.")
# ---------------- 2 framework
a("## 2. (a) Framework state {.pb}")
a('''**Pipeline (conjunctive).** Genesis → Nexus → Oasis (salience gate, threshold 0.65) → PrinciplesGate / AdaptOrDie → NaCl polarity mesh → Dictator → Transcriber → Levy → damper (homeostasis, rest load 40) → delta reconciliation → isolate / recombine. Sponge holds buffered items. Code: `metastasis_native/oro_native.py`, `oro_mesh.py`, the `oroboro-relay` core, `metastatic_cascade_model.SpongeCompartment`. Mechanics (zipper, DNA, mRNA, RBC, WBC, plumbing, repeater) are **toggles, off by default**; with all off the output is bit-identical to before (90/90 runs).

**Settled results (model outputs, not measurements).**
- **Cancer:** only *upstream admission* (threshold up, permissiveness down) shrinks colonies and the dormant pool; post-settling levers zero colonies but leave the pool at 4.8–10.4 (`zipper_dna_blood`, `combined_report`).
- **Launch:** only a *paid late repeater burn* locks; the 12.6 kg dart at 0° / 80 km evacuated exit; f_p 0.05 locks all 14 sites; the straw residual floor is ≈595 m/s (f_p ≈ 0.126).
- **Stripped baseline** keeps only the weak lever ordering.
- **v2 integrated pass** (one-page brief): 84 findings, 307 edges, 23 iterations.

**Open items.** Calibration toward 21.7% / 10.38 not closed; PrinciplesGate never fires on the original rules (0 modifications, 0 vetoes everywhere; holds appear only from the added proofread rule); epilepsy-sim; Swift not compiled; four consensus rows closed as bookkeeping only; `gate_component` cfg bug.''')
a("**Existing deliverables (paths under `/workspace/oroboro-research/`):** `combined_report/Oroboro_OnePage_Engineer_Brief_v2.pdf`, `diagnostic_report/Oroboro_Diagnostic_Report.pdf`, `ip_screen/Oroboro_IP_Screen_for_Counsel.pdf`, `attribution_report/Oroboro_Attribution_Gradient_Report.pdf`, `stripped_baseline/Stripped_Baseline_Addendum.pdf`, `zipper_dna_blood/Zipper_DNA_Blood_Addendum.pdf`, `magnetic_launch_case_study/*.pdf` (Redstone repeater, GoalSeek continuation, Goldilocks case study and others).")
# ---------------- 3 new insights
a("## 3. (b) New insights from this session {.pb}")
a('''- **Zipper / DNA / mRNA / RBC / WBC** (`zipper_dna_blood/Zipper_DNA_Blood_Addendum.pdf`): only the mRNA toggle (transient decay in the Levy EMA) moves the combined cancer result (colony 0.135→0.060, pool 6.30→4.81 at g1.0); lenient WBC cuts the pool to 2.25; strict WBC, RBC and the zipper slider with rigid material do nothing; "frustrated loops feed the dormant pool" is falsified (Spearman ρ ≈ −0.8 across 60 settings). Launch side: zipper tolerance matters only for the repeater above ≈0.3° per burn; neither it nor RBC sealing closes the straw gap.
- **IP screen for counsel** (`ip_screen/Oroboro_IP_Screen_for_Counsel.pdf`): everything reviewed is public; 15+2 possibly patentable candidates, all published, no prior-art search; 19 of 30 repos MIT-licensed; trade-secret room is thin; AI assistance is pervasive (104 of 121 scored items). Not legal advice.
- **Attribution gradient** (`attribution_report/Oroboro_Attribution_Gradient_Report.pdf`): 121 scored items; 51 her original, 17 her adaptation, 24 jointly derived, 10 existing as-is, 19 already existing; 21 flagged uncertain.
- **Magnetic-launch files:** `magnetic_launch_case_study/` (Goldilocks, GoalSeek continuation, Redstone repeater, guidance kite/line/straw, light sail, plumbing, ondulatory strings, fur fabric, dreamcatcher weave, geography/launch sites), with `outputs/`, `scripts/`, `runtime/`, `refs/`.
- **Gills / Zamboni search:** searched her materials for gill and Zamboni analogues; **found nothing** (no file or run uses either).
- **New method findings from the Peterson pass (this run):** (i) Oasis admission is highly sensitive to how the novelty / coherence / tension features are defined (Run A commit 17, Run B role-based 4, Run C no-recency 6); (ii) Oasis "novelty" (rank of entry into the record) is **not** the legal meaning of "new evidence": the collision is flagged and Run C removes it; (iii) the loop does not reach a fixed point on a claim graph: the relay's isolate step rotates through clusters, so state settles into a **limit cycle** (period 10 in Run A) and is reported as such; (iv) mesh frustration appears only where two sourced statements are *partially* in agreement or differently attributed (2 odd loops); (v) PrinciplesGate and AdaptOrDie never fire on text claims.''')
# ---------------- 4 Peterson
a("## 4. (c) Peterson: what exists, method, public-source fact check {.pb}")
a('''**Plain statement.** No earlier Oroboro synthesis of the Peterson claims exists in Caitlyn's chats, files, Drive or repos (section 1). What follows is a first, clearly labelled **speculative structural mapping**: it shows how her pipeline *would structurally process* the claims and counter-claims. It does not weigh evidence, decide any claim, or estimate any probability.

**Method (all glue is labelled).**
- **Nodes** are claims as stated by a named public source, each with a short excerpt verified against a saved copy of the source text (84 nodes; 83 quoted and verified, 1 open-item node has no quote). Excerpts marked "as read" for web-only items were transcribed from what I actually read.
- **Edges** are typed: `support` and `contradict` carry mesh polarity; `same_lever` (co-cited / describes the same thing) and `provenance` (containment, filed-with) are neutral (weight 0.4 in the Levy graph). No `supersede` edges; **no edge is marked repaired**, so frustrated edges stay frustrated; contradictions are flagged and never resolved.
- **Oasis features (glue):** novelty = chronological rank of entry into the record (not legal "new evidence"); coherence = 0.5·min(1, distinct source URLs / 3) + 0.5·mesh lock fraction; tension = contradiction share + (1 − lock); resonance = Levy salience. Run A uses a flat Levy kind; B role-based kinds; C removes recency; D keeps primary sources only.
- **Primary sources:** Cal. Supreme Court opinion *People v. Peterson* (Aug 24, 2020), Judge Hill's Order of Apr 27, 2026 (OCR'd), Exh. 1 (Doubilet) and Exh. 3 (Feagin). **Secondary:** DA fact sheet and press release, LAIP release, news, and advocacy-hosted copies of exhibits/transcripts (pwc-sii.com, scottpetersonappeal.org), which are flagged wherever used.
- Component code is imported **unchanged**; every node is scored simultaneously each iteration; loop iterates to convergence or a detected limit cycle (periods up to 40, weights within 1e-6; no thresholds tuned to force convergence).''')
a("### 4.1 Public-source fact check: where common statements differ from the sources")
a('''| Statement or common paraphrase | What the sources say | Source | Flag |
|---|---|---|---|
| "Doubilet shows Conner died later than Dec 23" | Doubilet's declaration places death Dec 28, 2002 – Jan 5, 2003 against DeVore's Dec 21–24 (avg Dec 23). The Order says the declaration is **not "new"** (repeats Jeanty's 2015 theory) and the claim is barred | [Exh. 1](%s), [Order](%s), [opinion](%s) | The word "new" is contested: the petition says the *underlying data* is new; the Order says the methodology and conclusion are not |
| "DeVore used 1984 data" | Claims say DeVore's equations came from a 1984 article based on a 1979–80 cross-sectional study; the Order reports Jeanty saying the formula came from one 1984 study and should have used another 1984 study | [Exh. 1](%s), [Order](%s) | What DeVore himself said at trial about the basis is **not confirmed** in the opinion text read |
| "The hair in the boat is Laci's" | Hair clamped in pliers under a boat seat; **mtDNA** of a fragment matched a reference sample from Laci's mother (**same maternal lineage**) | [opinion](%s) | mtDNA cannot single out one individual; the precise wording is "maternal lineage" |
| "The cement came from the trailer" vs "from the workbench" | The Order names the **flatbed trailer** (pp. 46–47) in one place and a **makeshift workbench** at the warehouse (p. 113) in another | [Order](%s) | Internal difference in the Order (OCR'd text); original pages not re-checked. Mesh edge `T.cement`–`T.cement_workbench` is one of the 2 frustrated edges |
| "One tarp" vs "boat cover and tarp in the truck" | Opinion: umbrellas and **a tarp** in the truck bed; Order p. 113: **both the cover and the blue tarp**; preliminary-hearing summaries: umbrellas wrapped in a blue tarp with the brown canvas cover bunched up | [opinion](%s), [Order](%s), [Modesto Bee](%s) | Descriptions differ; unreconciled (edge `TA.two_items`–`TA.truck_dec24`) |
| "Boat never registered" vs "paperwork filed" | Opinion: never registered the boat. Defense-side site: his own name and address went to the DMV on 12-9-02 | [opinion](%s), [defense-side](%s) | Unreconciled; a seller's transfer notice is not necessarily a registration |
| "Paid $1,500" / "$1,400 cash" | Listed at $1,500; reported price $1,400 in cash (14 $100 bills per the seller via CNN) | [CNN](%s), [advocacy page](%s) | Price figure is second-hand |
| "Over 300 recorded calls" | AP/CBS report "more than 300 calls"; the call chart lists roughly three dozen entered as exhibits (Dec 16, 2002 – Feb 19, 2003) | [CBS](%s), [exhibit page](%s) | Count not confirmed in a court record I read |
| "Eiffel Tower call from a vigil" | Opinion: he called "from a vigil"; CNN: "minutes before" it; Dec 31 call(s) | [opinion](%s), [CNN](%s) | Exact times differ across sources |
| "Judge Hill threw out the case" | Judge Elizabeth M. Hill (San Mateo Superior) on Apr 27, 2026 **declined to issue an order to show cause and denied all 14 claims** of the Aug 4, 2025 third petition; barred claims not within the actual-innocence exception | [Order](%s), [DA release](%s) | A denial of a habeas petition is not a finding on guilt or innocence |
| "An appeal is pending" | LAIP says it will appeal; DA says the team vowed to challenge; a separate Juror 7 matter was pending in the Cal. Supreme Court as of May 12, 2026 | [LAIP](%s), [DA](%s) | **No filing confirmed** |
| Trial verdict / sentence dates | Guilt verdict Nov 12, 2004; penalty verdict Dec 13, 2004; sentence Mar 16, 2005; 2020 opinion affirmed guilt phase, reversed the death sentence | [LA Times](%s), [opinion](%s) | Later re-sentencing not retrieved |
| "Cheng placed the bodies' origin at Brooks Island" | Cheng: estimated location for Conner near the southern tip of Brooks Island, no likely location for Laci; Feagin (Delft3D, 2025): that anchor point "unlikely", most probable origin south of Point Isabel around the Albany Bulb | [opinion](%s), [Exh. 3](%s) | Both are model-based; Order treats the Feagin claim as not new |
''' % (NP.EX1, NP.ORD, NP.J, NP.EX1, NP.ORD, NP.J, NP.ORD, NP.J, NP.ORD, NP.MODBEE, NP.J, NP.SBOAT, NP.CNNPRE, NP.PWCBOAT, NP.CBS12, NP.E195D, NP.J, NP.CNN, NP.ORD, NP.DAPR, NP.LAIP, NP.DAPR, OV.LATIMES, NP.J, NP.J, NP.EX3))
# ---------------- 5 evidence nodes
a("## 5. Evidence nodes: trial, Frey phone evidence, vehicles / boat / trailer, tarp {.pb}")
a("Gate column = Oasis gate in pass 1 (A) → pass 2 (A, warm start); C = commit, B = buffer, R = recycle. 'Buffer' is not 'rejected': it means held in the Sponge, not committed.")
a("### 5.1 Trial evidence (2004), as summarized in the 2020 opinion"); a(nodetable({"T"}))
a("### 5.2 Amber Frey phone and recording evidence"); a("Frey's calls and the police-assisted recordings: dates, what was played, call logs and records, her testimony, and how later proceedings characterize it. Items resting on advocacy-hosted copies are flagged; only short excerpts are quoted."); a(nodetable({"F"}))
a("### 5.3 Vehicles, trailer and boat"); a("Warehouse and residence are in **Modesto** (opinion); no street address is used and neither is drawn on the Bay map (they are about 90 miles from the marina)."); a(nodetable({"V"}))
a("### 5.4 Tarp, boat cover and umbrellas"); a("No source I found reports a separate \"tarp-covered item\" beyond the boat cover, blue tarp and umbrellas listed here; searched: opinion, Order, DA fact sheet, news, advocacy pages. **Not found / unconfirmable.** Wet or moved items found: the boat cover had a wet stain and strong gasoline odor (Order p. 113; opinion); the umbrellas were moved from the truck to the yard within three days (Modesto Bee)."); a(nodetable({"TA"}))
# ---------------- 6 claim vs counter
a("## 6. Post-conviction claims set against the trial evidence {.pb}")
a("Each row is a `contradict` edge in the graph: a claim or statement and the counter-statement it is set against, with the stated basis. **Nothing is marked resolved.** Gate = pass 1→pass 2 (C commit, B buffer, R recycle).")
rows = ["| # | statement A | statement B | basis | gate A | gate B |", "|---|---|---|---|---|---|"]
for i, c in enumerate(A["delta_reconciliation"]["contradictions"], 1):
    rows.append(f"| {i} | `{c['a']}` | `{c['b']}` | {short(c['basis'], 150)} | {gate1[c['a']]}→{gate2[c['a']]} | {gate1[c['b']]}→{gate2[c['b']]} |")
a("\n".join(rows))
a("**Post-conviction claim nodes:** " + ", ".join(f"`{n['id']}`" for n in NP.N if n['id'].startswith('P.')) + ". Dispositions: " + ", ".join(f"`{n['id']}`" for n in NP.N if n['id'].startswith('D.')) + ". Node text and sources are in section 12.")
a("**Reading the table structurally (not evidentially).** The scientific claims sit in contradict pairs (Doubilet / Jeanty vs DeVore; Feagin vs Cheng). The Order's Feagin disposition is a further contradict edge against the claim; the Doubilet disposition is linked by *support* to the Order's 'same theory' reasoning and to the earlier-ruling node. The dispositions are *procedural* (barred, not new, no prima facie showing), so the hub keeps the scientific disagreement open rather than closing it. The two frustrated edges are the only places the mesh could not assign consistent polarity.")
# ---------------- 7 pass 1
a("## 7. Pass 1: every hub component, the loop, frustrated edges, what never fired {.pb}")
a(f'''**Confirmed from the run logs (`peterson_pass/peterson_pass_result.json`, Run A):** {A['n_nodes']} nodes, {A['n_edges']} edges ({A['edge_types']}). The loop ran **{A['iterations']} iterations** and then the state repeated with **period {A['period']}** (limit cycle; weights within 1e-6): this is **not a fixed point**. The Oasis gates were fixed from iteration **{A['first_fixed_gate_iteration']}**: commit {g3(A)['commit']} / buffer {g3(A)['buffer']} / recycle {g3(A)['recycle']}.''')
def comp_table():
    r = ["| component (her code) | role in this run | pass-1 log output | fired / applied? |", "|---|---|---|---|"]
    r.append(f"| **Genesis** | identity ledger; mirrors every node ('I am the OG avatar', weight ∞); anchors polarity | seeded {A['mesh']['components_seeded_by_genesis']} polarity components | applied |")
    r.append(f"| **Nexus** | registry; recombines parts; telemetry archive | {A['nexus']['registered']} entries (84 nodes + state); {A['nexus']['archived_telemetry']} telemetry rows | applied |")
    r.append(f"| **Oasis** (0.65, `make_env`) | salience gate over all nodes each iteration | commit {g3(A)['commit']} / buffer {g3(A)['buffer']} / recycle {g3(A)['recycle']}; threshold stayed 0.65 | applied |")
    r.append(f"| **PrinciplesGate** (`apply_score`, `veto`, `proofread`) | rules on score and commits | {A['principles_gate']['score_modifications_total']} score changes, {A['principles_gate']['vetoes_total']} vetoes in {A['iterations']} iterations | **ran, never fired** |")
    r.append("| **AdaptOrDie** | acts on cells that fail repeatedly at a niche | no output | **not applicable** to text claims |")
    r.append(f"| **NaCl PolarityMesh** | consensus; frustrated odd loops | {A['mesh']['mesh_nodes']} nodes / {A['mesh']['mesh_edges']} edges; inversion holds: {A['mesh']['inversion_holds']}; **{len(A['mesh']['frustrated'])} frustrated edges** | applied |")
    r.append(f"| **Dictator / Transcriber** | stream-to-text per kind → chronicles | {A['transcriber']['chronicles']} chronicles (e.g. `{A['transcriber']['sample'][0]}`, `{A['transcriber']['sample'][-1]}`); anonymous (critical) log {A['transcriber']['anonymous_log']} | applied; critical kinds **never used** in Run A (flat kind) |")
    r.append(f"| **LevyLedger** | weight/toll ledger; EMA feeds damper; Levy salience propagates over agree edges | cumulative weight {A['levy']['total_weight']:.0f}; final pulse {A['history'][-1]['pulse']:.0f} (EMA {A['levy']['ema']:.1f}) | applied |")
    r.append(f"| **Sponge** (`SpongeCompartment`) | holds buffered claims | held {A['sponge']['final_held']} of capacity 50 (fill {A['sponge']['final_fill']:.2f}), hard cap 100 never reached | applied |")
    r.append(f"| **Delta reconciliation** (relay isolate / recombine) | reduced per-cluster copy vs whole | {A['relay']['isolations']} isolations; {len(A['delta_reconciliation']['contradictions'])} contradictions flagged, **0 resolved**; clusters {len(A['clusters'])}, largest hub `{A['clusters'][0]['hub']}` (share {A['clusters'][0]['share']:.3f}) | applied; reconciliation never *closes* a contradiction by design |")
    r.append(f"| **Damper / homeostasis** | pressure raises the admission threshold | max pressure over run {maxp(A):.3f}; H final {A['principles_gate']['final_H']:.2f}; rest load 40 | applied; **no spike** (pressure ≈ 0) |")
    r.append("| **Relay `OroboroPipeline`** | the recursive loop (isolate → reduce → process → reconcile → recombine) | see period / iteration counts | applied |")
    return "\n".join(r)
a(comp_table())
a("**Frustrated edges that stayed frustrated (pass 1, all four variants):**")
for f in frust: a(f"- `{f['a']}` ↔ `{f['b']}` ({f['type']}): {f['basis']}")
a("**Never fired / did not apply:** PrinciplesGate rules (0 and 0); AdaptOrDie; Dictator critical kinds / anonymous log (Run A); damper pressure spike; Sponge hard cap; no contradiction reached 'resolved'; no `supersede` or 'repaired' edge exists.")
rows = ["| variant | nodes / edges | iterations | end state | gates commit/buffer/recycle | frustrated | clusters |", "|---|---|---|---|---|---|---|"]
for k, r in R1.items(): rows.append(f"| {k} | {r['n_nodes']} / {r['n_edges']} | {r['iterations']} | {r['status'].split(' (')[0]} | {g3(r)['commit']}/{g3(r)['buffer']}/{g3(r)['recycle']} | {len(r['mesh']['frustrated'])} (same two) | {len(r['clusters'])} |")
a("\n".join(rows))
# ---------------- 8 maps
a("## 8. Maps: geographic base map and hub structure map {.pb}")
a(f"<figure><img src='peterson_pass/maps/fig_geo_map.png' class='wide' alt='Geographic base map'><figcaption class='caption'>Map 1 · <code>/workspace/oroboro-research/state_summary/peterson_pass/maps/fig_geo_map.png</code>. Water: U.S. Census TIGER/Line 2023 AREAWATER (public domain). Places: © OpenStreetMap contributors (ODbL) via Nominatim. Points only where a source names the place, all approximate. Dashed ring around Brooks Island is **schematic, from the opinion's phrase 'near … Brooks Island'**. Cheng and Feagin arrows are **schematic, from description in Exh. 3 / the Order**; no currents are computed or invented. Measured between named reference points on this map: marina to Point Isabel {GEO['measured_mi']['marina_to_point_isabel_mi']:.1f} mi; Brooks Island south tip to Point Isabel {GEO['measured_mi']['brooks_south_tip_to_point_isabel_mi']:.1f} mi. The warehouse and residence (Modesto) are off the map.</figcaption></figure>")
a("<figure><img src='peterson_pass/maps/fig_hub_structure.png' class='wide' alt='Hub structure map'><figcaption class='caption'>Map 2 · <code>/workspace/oroboro-research/state_summary/peterson_pass/maps/fig_hub_structure.png</code>. Data flow through the hub and the recursive loop; counts are from pass 1 (Run A).</figcaption></figure>")
# ---------------- 9 overlays
a("## 9. Overlay stage: composite map, composite timeline, overlay anchors {.pb}")
a(f"<figure><img src='peterson_pass/maps/fig_overlay_geo.png' class='wide' alt='Overlay 1'><figcaption class='caption'>Overlay 1 · <code>/workspace/oroboro-research/state_summary/peterson_pass/maps/fig_overlay_geo.png</code>. Bay map with Berkeley Marina (launch point; Dec 24 parking receipt, Dec 28 dog work, January trips as chips), Brooks Island fishing area (schematic ring), the recovery sites (Point Isabel for Laci, direction-only mark for Conner), the Cheng and Feagin schematic overlays, the trial-evidence points, the pass-1 frustrated edge F1 and the scientific-claim deltas. The reference-point gap Brooks Island south tip ↔ Albany Bulb is {MEAS['cheng_south_tip_to_albany_bulb_km']:.1f} km ({MEAS['cheng_south_tip_to_albany_bulb_mi']:.1f} mi): map geometry only, not a body path. Warehouse and residence: Modesto, off map.</figcaption></figure>")
a("<figure><img src='peterson_pass/maps/fig_overlay_timeline.png' class='wide' alt='Overlay 2'><figcaption class='caption'>Overlay 2 · <code>/workspace/oroboro-research/state_summary/peterson_pass/maps/fig_overlay_timeline.png</code>. Timeline from Nov 2002: Frey calls/recordings, boat purchase and storage, vehicles/trailer, tarp/cover/umbrellas, recoveries, trial, post-conviction filings and rulings. Panel A2 shows the four stated dates for Conner's death side by side (pass-1 scientific-claim deltas). Red outline = endpoint of a pass-1 frustrated edge. Every event is listed with its source under the figure; the defense expert's interval is open-ended and was not given an end date.</figcaption></figure>")
a("**Overlay anchors (pass-2 nodes).** `G.*` are map features; `TL.*` are dated windows. They carry no claim of their own; each inherits the earliest origin date of its members, so drawing the map creates no 'novelty'. Edges to members are neutral (`colocated_space` / `colocated_time`, weight 0.4, labelled structural).")
rows = ["| anchor | what it ties together | members | on Bay map? | pass-2 gate (warm) |", "|---|---|---|---|---|"]
for i, v in OV.G.items(): rows.append(f"| `{i}` | {v[0]} | {len(v[1])} | {'yes' if v[2] else 'no (Modesto)'} | {gate2[i]} |")
for i, v in OV.TL.items(): rows.append(f"| `{i}` | {v[0]} ({v[1]} date) | {len(v[2])} | n/a | {gate2[i]} |")
a("\n".join(rows))
a("**Dated events used** (all from sources already in the node set; `None` = not retrieved):")
a("| # | date | event | source |\n|---|---|---|---|\n" + "\n".join(f"| {i+1} | {e[0]}{'' if e[0]==e[1] else ' to ' + e[1]} | {e[2]} | {e[5]} |" for i, e in enumerate(sorted(OV.EV, key=lambda e: (e[0], e[1])))))
# ---------------- 10 pass 2
a("## 10. Pass 2: overlaid composite through the full hub, and what changed {.pb}")
a("**Note on the mesh in passes 1 and 2:** both ran her NaCl polarity mesh as a *2-D signed graph* (no coordinates, because her code defines none). The 3-D lattice version is section 11.")
def gstr(g): return f"{g['commit']} / {g['buffer']} / {g['recycle']}"
a(f'''**Pass 2 input:** pass-1 graph + 16 overlay anchors + {W['edge_types']['colocated_space']} spatial and {W['edge_types']['colocated_time']} temporal co-location edges ({W['n_nodes']} nodes, {W['n_edges']} edges), all components, same code. **Warm start** feeds the pass-1 final Levy weights back in; a **cold start** (no feedback) is also run to check for path dependence.

| | pass 1 (A) | pass 2 warm | pass 2 cold |
|---|---|---|---|
| nodes / edges | {A['n_nodes']} / {A['n_edges']} | {W['n_nodes']} / {W['n_edges']} | {C['n_nodes']} / {C['n_edges']} |
| iterations to end state | {A['iterations']} | {W['iterations']} | {C['iterations']} |
| end state | limit cycle, period {A['period']} | limit cycle, period {W['period']} | limit cycle, period {C['period']} |
| gates fixed from iteration | {A['first_fixed_gate_iteration']} | {W['first_fixed_gate_iteration']} | {C['first_fixed_gate_iteration']} |
| Oasis commit / buffer / recycle (all nodes) | {gstr(g3(A))} | {gstr(g3(W))} | {gstr(g3(C))} |
| Oasis commit / buffer / recycle (original 84 only) | {gstr(cw['gates'][0])} | {gstr(cw['gates'][1])} | {gstr(cc['gates'][1])} |
| gate changes among the original 84 | — | {cw['n_gate_changes']} | {cc['n_gate_changes']} |
| frustrated edges | {len(A['mesh']['frustrated'])} | {len(W['mesh']['frustrated'])} | {len(C['mesh']['frustrated'])} |
| new / resolved frustrated edges | — | {len(cw['new_frustrated'])} / {len(cw['resolved_frustrated'])} | {len(cc['new_frustrated'])} / {len(cc['resolved_frustrated'])} |
| mesh nodes / edges; Genesis components | {A['mesh']['mesh_nodes']} / {A['mesh']['mesh_edges']}; {A['mesh']['components_seeded_by_genesis']} | {W['mesh']['mesh_nodes']} / {W['mesh']['mesh_edges']}; {W['mesh']['components_seeded_by_genesis']} | {C['mesh']['mesh_nodes']} / {C['mesh']['mesh_edges']}; {C['mesh']['components_seeded_by_genesis']} |
| contradictions flagged / resolved | {len(A['delta_reconciliation']['contradictions'])} / 0 | {len(W['delta_reconciliation']['contradictions'])} / 0 | {len(C['delta_reconciliation']['contradictions'])} / 0 |
| PrinciplesGate score changes / vetoes | {A['principles_gate']['score_modifications_total']} / {A['principles_gate']['vetoes_total']} | {W['principles_gate']['score_modifications_total']} / {W['principles_gate']['vetoes_total']} | {C['principles_gate']['score_modifications_total']} / {C['principles_gate']['vetoes_total']} |
| Levy final pulse (admitted claims, flat kind) / EMA | {A['history'][-1]['pulse']:.0f} / {A['levy']['ema']:.1f} | {W['history'][-1]['pulse']:.0f} / {W['levy']['ema']:.1f} | {C['history'][-1]['pulse']:.0f} / {C['levy']['ema']:.1f} |
| Sponge held (of capacity 50) | {A['sponge']['final_held']} | {W['sponge']['final_held']} | {C['sponge']['final_held']} |
| Transcriber chronicles / anonymous log | {A['transcriber']['chronicles']} / {A['transcriber']['anonymous_log']} | {W['transcriber']['chronicles']} / {W['transcriber']['anonymous_log']} | {C['transcriber']['chronicles']} / {C['transcriber']['anonymous_log']} |
| clusters; largest hub (share) | {len(A['clusters'])}; `{A['clusters'][0]['hub']}` ({A['clusters'][0]['share']:.3f}) | {len(W['clusters'])}; `{W['clusters'][0]['hub']}` ({W['clusters'][0]['share']:.3f}) | {len(C['clusters'])}; `{C['clusters'][0]['hub']}` ({C['clusters'][0]['share']:.3f}) |
| damper max pressure | {maxp(A):.3f} | {maxp(W):.3f} | {maxp(C):.3f} |
''')
a("### What changed between pass 1 and pass 2")
gc = "; ".join(f"`{g['id']}` {g['p1']}→{g['p2']}" for g in cw["gate_changes_original_nodes"]) or "none"
a(f'''- **Frustrated edges: no change.** The same two (`T.cheng`↔`P.feagin15`, `T.cement`↔`T.cement_workbench`) stay frustrated; **none new, none resolved**. This is by construction and is reported as such: the overlay adds only neutral co-location edges, which carry no mesh polarity, and no edge is marked repaired. The overlay *located* the two frustrated edges (F1 on the Bay map between the Brooks Island and Albany Bulb reference points; F1/F2 on the timeline at the trial period, the 2015 filing, Dec 27, 2002 and the Apr 2026 Order) but did not change them.
- **Oasis admissions (warm start):** original-node gates changed for {cw['n_gate_changes']} node(s): {gc} (both commit→buffer). Overall commit {g3(A)['commit']}→{g3(W)['commit']}, buffer {g3(A)['buffer']}→{g3(W)['buffer']}. All 16 overlay anchors were buffered (none committed) in the warm run.
- **Path dependence (honest flag):** the **cold** start gives a different end state: no original-node gate changes, but commit {g3(C)['commit']} (incl. `TL.w8_2025_2026` committed), period {C['period']}, and a different largest cluster (`{C['clusters'][0]['hub']}` share {C['clusters'][0]['share']:.2f}). So the pass-2 Oasis and cluster result **depends on whether pass-1 weights are fed back**; it should be read as a structural sensitivity, not a finding.
- **Levy weights:** rank correlation of Levy weights among the original 84 nodes, pass 1 vs pass 2 warm: **{cw['rank_corr']:.2f}** (cold: {cc['rank_corr']:.2f}). Largest relative movers among the original nodes (share of original-node weight, pass 1 → 2): ''' + "; ".join(f"`{m['id']}` {m['share1']:.4f}→{m['share2']:.4f} (×{m['ratio']})" for m in cw["top_movers"][:6]) + f'''. The cause of these shifts was not isolated (the movers include nodes with and without overlay links; the 16 anchors and 118 neutral edges change how weight is redistributed); the largest hub stays `D.da` ({A['clusters'][0]['share']:.3f} → {W['clusters'][0]['share']:.3f}).
- **Convergence:** pass 2 reaches its limit cycle faster ({W['iterations']} vs {A['iterations']} iterations; period {W['period']} vs {A['period']}), again a limit cycle rather than a fixed point.
- **Variants B and C in pass 2** (role-based Levy kinds; no recency): commit drops to 3 of 100 in both, period 2; B's largest hub becomes `{R2['P2_B_overlay']['clusters'][0]['hub']}` and C's `{R2['P2_C_overlay']['clusters'][0]['hub']}`: further evidence that admissions track feature definitions more than content. Frustrated edges are the same two in all four pass-2 runs.
- **Never fired, again:** PrinciplesGate (0/0), AdaptOrDie (n/a), damper spike (max pressure {maxp(W):.3f}), critical-kind log.''')
# ---------------- 11 reading + limits
a(AD.fragment("11"))
a("## 12. Speculative structural reading, limits and open items {.pb}")
a('''**How the pipeline would process the Peterson claims (structural reading only).**
1. **Genesis / Nexus** register each claim with its source and anchor each connected component of support/contradict edges to the identity ledger.
2. **Oasis** admits claims by salience; the glue makes this sensitive: by construction the score rises with novelty rank (later entry into the record), tension (contradiction share) and number of distinct sources. 'Buffer' (the Sponge) holds most claims; that is a bookkeeping state, not a weight of evidence.
3. **NaCl mesh** keeps agreement and contradiction as signed edges; contradictions between a claim and its counter-claim are *consistent* (opposite charge). Only two places are frustrated, where a statement is *partly* supported and partly contradicted, or two sources name different matching objects.
4. **Delta reconciliation + damper** isolate each cluster, compare its reduced copy with the whole, and **flag** disagreements; with no 'repaired' or 'supersede' edge nothing is closed. The structure that results: a contested scientific core (fetal-age dating; Bay transport modeling), a contested object-matching core (cement debris), and a large procedural cluster (Order, DA, LAIP statements) that the hub weights heavily because it is densely linked.
5. **Levy / Sponge / Transcriber** record the passes; none of the safety components (PrinciplesGate, AdaptOrDie, damper spike) are triggered.

**What this does not do:** it does not test, weigh or rank any claim; it contains no case data; it makes no statement about who is right; and it makes no forensic, scientific or medical judgment.

**Limits and open items.**
- The Order and the exhibits were OCR'd; page cites such as pp. 46–47 and p. 113 are from OCR text and were not re-checked against the original pages.
- Web-only items were read through search snippets or page fetches; advocacy-hosted pages (pwc-sii.com, scottpetersonappeal.org) are secondary copies and are flagged. Court-record originals for trial exhibits and transcripts were not retrieved.
- Not confirmable here: boat make/model from a court record; whether the sale price included the trailer; Jan 10, 2003 wiretap date; which recorded call the Order means by "his recorded statement to Frey"; call counts; any appeal filing; the 2020 ruling on the first petition (read only as described in the Order); re-sentencing; a "tarp-covered item" report beyond the cover, tarp and umbrellas.
- The "Nov 1, 2003" bag-return date on a defense-side page cannot be right for a Dec 2002 case; flagged.
- Oasis features, coherence and tension are labelled glue; Run B/C show admissions move with them. Novelty ≠ legal "new".
- The loop reaches limit cycles, not fixed points (periods 2–12 in pass 1, 2–6 in pass 2). Warm vs cold pass 2 differ (section 10). Passes 1 and 2 treated the mesh as a graph only; the 3-D lattice pass (section 11) uses an embedding I added, because her code defines no geometry.
- Overlay points are approximate and only where a source names the place; no current vectors; no street addresses; the warehouse and residence are not on the Bay map.
- Open Oroboro items from section 2 remain.''')
# ---------------- 12 appendix
a("## 13. Appendix: node register with sources, output paths {.pb}")
a("All 100 nodes (84 claim nodes + 16 overlay anchors). Gate = Oasis gate pass 1 → pass 2 (warm). Overlay anchors have no excerpt.")
rows = ["| id | domain | role | text | sources | p1→p2 |", "|---|---|---|---|---|---|"]
for n in ALL: rows.append(f"| `{n['id']}` | {n['domain']} | {n['role']} | {short(n['text'], 190)} | {srcs(n)} | {gate1.get(n['id'], '—')}→{gate2[n['id']]} |")
a("\n".join(rows))
a('''**Output paths (all under `/workspace/oroboro-research/state_summary/`):** `Oroboro_State_Summary_2026-11-28.md`, `.html`, `.pdf`; `peterson_pass/peterson_pass.py` (the loop; pass 1 and pass 2), `nodes_p.py`, `edges_p.py`, `overlay_p.py`, `compare_passes.py`, `verify_quotes.py`, `peterson_pass_result.json`, `peterson_pass2_result.json`, `pass_comparison.json`, `sources/` (saved public texts and `excerpts_web.txt`), `maps/fig_geo_map.png`, `maps/fig_hub_structure.png`, `maps/fig_overlay_geo.png`, `maps/fig_overlay_timeline.png`, `maps/geo_measurements.json`, `maps/overlay_measurements.json`. **3-D mesh addendum:** `peterson_pass/mesh3d.py`, `analyze3d.py`, `make_3d_figs.py`, `peterson_3d_result.json`, `peterson_3d_analysis.json`, `maps/fig_3d_L1_views.png`, `maps/fig_3d_L2_frustration.png`, `maps/fig_3d_frustrated_loops.png`; standalone `Oroboro_3D_Mesh_Addendum_2026-11-28.pdf`.''')
text = "\n\n".join(md)
(H / "Oroboro_State_Summary_2026-11-28.md").write_text(text)
body = markdown.markdown(text, extensions=["tables", "md_in_html", "attr_list", "sane_lists"])
body = body.replace('<h2 id="contents">', '<h2 class="notoc" id="contents">')
css = (H / "style.css").read_text()
html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Oroboro state summary and the Peterson claims, 2026-11-28</title><meta name="author" content="Caitlyn Randels"><style>{css}</style><base href="file://{H}/"></head><body>{body}</body></html>'
(H / "Oroboro_State_Summary_2026-11-28.html").write_text(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(H / "Oroboro_State_Summary_2026-11-28.pdf"), "file://" + str(H / "Oroboro_State_Summary_2026-11-28.html")], check=True, capture_output=True)
print("built", len(text))
