#!/usr/bin/env python3
"""Path-trace + 3-D topo report (t115u). Hub language throughout; speculative; no verdict."""
import json, sys, subprocess, pathlib, markdown
H = pathlib.Path("/workspace/oroboro-research/state_summary"); PP = H / "peterson_pass"
src = open(H / "build_report.py").read().split('text = "\\n\\n".join(md)')[0]
g = {}; exec(src, g); OLD = g["md"]; NP, OV = g["NP"], g["OV"]; nodetable = g["nodetable"]; short = g["short"]
TS = json.load(open(PP / "topo/topo_samples.json")); TP = json.load(open(PP / "topo/topo_pass_result.json"))
A3 = json.load(open(PP / "peterson_3d_analysis.json")); R2 = json.load(open(PP / "peterson_pass2_result.json")); R1 = json.load(open(PP / "peterson_pass_result.json"))["A_primary"]
p1, p2w, p2c = TP["pass1T"], TP["pass2T_warm"], TP["pass2T_cold"]; l1w, l1c, l3w, l3c = TP["L1T_time_warm"], TP["L1T_time_cold"], TP["L3D_depth_warm"], TP["L3D_depth_cold"]
L1, L3 = TP["L1T_time"], TP["L3D_depth"]; O1 = A3["L1_parity_matched"]; o1w = A3["L1_parity_matched_warm"]
P = TS["points"]; DEM = TS["dem"]; FP = "/workspace/oroboro-research/state_summary/peterson_pass/maps/"
def gs(d): return f"{d['commit']} / {d['buffer']} / {d['recycle']}"
def relabel(t): return t.replace("| id | role | what the source says (neutral paraphrase) | short excerpt (verified) | sources | flag | gate p1→p2 |", "| Genesis ledger id | role | what the source says (neutral paraphrase) | short excerpt (verified) | sources | flag | Oasis gate p1→p2 |")
md = []; a = md.append
a('''<div class="titlepage"><p class="kicker">Oroboro · path trace on 3-D topography · 28 November 2026</p><h1 class="title">The Peterson material through the Oroboro hub: armchair path tracing on real topo-bathymetry</h1>
<p class="subtitle">Genesis origin ledger, Nexus recombination, Transcriber chronicles, Oasis admission, the NaCl polarity mesh on a rock-salt lattice laid over the real Bay floor, and the recursive isolate → reduce → process → reconcile → recombine loop, rerun with every place set on NOAA / USGS elevation data.</p>
<p class="meta">Prepared for Caitlyn Randels · task PW-28 (t115u) · box time Nov 28, 2026 (America/Denver) · companion to Oroboro_State_Summary_2026-11-28.pdf and Oroboro_3D_Mesh_Addendum_2026-11-28.pdf (both kept)</p>
<div class="status"><b>Status.</b> Armchair path tracing and speculative structural modeling only. <b>No conclusion about guilt or innocence</b>, no forensic or medical judgment, and no drift or current is computed. Places are set where a public source names them; paths are schematic readings of source descriptions; heights and depths are <b>sampled from real DEMs</b>, never synthesized. No case numbers were simulated. Nothing was pushed to GitHub or sent to anyone.</div></div>''')
a('''## Contents {.notoc}
1. Hub glossary: how each component reads the Peterson material
2. Genesis origin ledger: sources, flags, and the fact-check register
3. Ledger entries: trial evidence, Amber Frey phone items, boat / trailer / vehicles, tarp / cover, later scientific claims and Nexus dispositions
4. Delta reconciliation register: the polar (contradict) edges the mesh holds open
5. Path-trace stage: places set on real 3-D topo-bathymetry (DEM sources, sampled values, paths)
6. Overlay stage: the composite map and timeline the paths ride on
7. Recursive loop rerun with topo-placed coordinates: pass 1, overlay pass 2
8. NaCl polarity mesh in 3-D on the terrain: L1T (z = time) and L3D (z = depth band)
9. Path-trace reading: how the components move and recombine the evidence in space
10. What changed versus the previous runs
11. Limits, flags, open items, and file paths
''')
# 1 glossary
a("## 1. Hub glossary: how each component reads the Peterson material {.pb}")
a(f'''Everything below is said in the hub's own terms. Each line gives the component as her code defines it, and what it does to this material.

| hub term | what it is in her code | what it does here |
|---|---|---|
| **Genesis origin ledger** | Genesis = Na (+1), weight ∞, root tag "I am the OG avatar"; mirrors every node | each claim enters as a ledger entry with its first public source, origin date and verified short excerpt; Genesis seeds polarity components ({p2w['mesh'][2]} in pass 2) |
| **Nexus register / archive / telemeter / recombine** | registry of parts; telemetry archive; recombines parts into a whole | registers every ledger entry and overlay anchor ({p2w['nexus']} entries in pass 2), archives one telemetry row per loop turn, recombines clusters after each isolate |
| **Transcriber chronicles / Dictator stream** | Dictator turns the stream into text by kind; Transcriber writes chronicles and an anonymous (critical) log | one chronicle per loop turn ({p2w['chronicles']} in pass 2); the critical-kind anonymous log stayed empty ({p2w['anon']}) |
| **Levy weight / toll** | LevyLedger: weight and toll per item; EMA feeds the damper; salience propagates over agree edges | sets each entry's weight; neutral co-location edges (space, time, topo, lattice) carry weight 0.4, support 1.0 |
| **Oasis admit / buffer / recycle** | salience gate, threshold 0.65 | admits (commits), buffers (holds in the Sponge) or recycles each entry every turn; buffered is not rejected |
| **NaCl polarity mesh lock / frustrated edges** | BFS 2-colouring from Genesis; an edge locks iff its endpoints carry opposite charge; odd loops stay frustrated | contradict edges and lattice bonds must lock across charge; support runs through a mediator; the frustrated knots are where no consistent ± exists |
| **Delta reconciliation** | invert the whole lattice and re-stabilize; inversion must hold | the knots survive inversion (inversion holds: {p2w['inversion_holds']}); no contradiction is ever marked resolved |
| **Damper / homeostasis** | pressure raises the admission threshold; rest load 40 | pressure never rose (max {p2w['maxp']:.3f}): the material never overloaded the hub |
| **Sponge** | SpongeCompartment, capacity 50, hard cap 100 | holds the buffered entries ({p2w['sponge']['final_held']} at the end of pass 2) |
| **Recursive loop** | relay OroboroPipeline: isolate → reduce → process → reconcile → recombine | every component runs every turn on all entries until the state repeats (limit cycle) |
| **PrinciplesGate / AdaptOrDie** | score rules, veto, proofread / niche-failure adaptation | ran, never fired ({p2w['pg'][0]} modifications, {p2w['pg'][1]} vetoes); AdaptOrDie has no analogue for text claims |

**What is mine, not hers (labelled glue).** The Oasis feature definitions (novelty = chronological rank, coherence, tension), the `colocated_space / time / topo` and `lattice` edge types, the rock-salt lattice geometry and its axes, and the schematic paths. Her code defines no coordinates; I add them and say so wherever they appear.''')
a(OLD[44].replace("Map 2 ·", "Hub structure map ·"))
# 2 Genesis ledger
a("## 2. Genesis origin ledger: sources, flags, and the fact-check register {.pb}")
a('''**Ledger state before this run.** No earlier Oroboro-on-Peterson synthesis exists in Caitlyn's chats, files, Drive or repos (checked earlier this session: transcripts, box files, Drive, GitHub code search; details in the state summary, section 1). Every entry below is new work from public sources.

**Ledger sources.** Primary: Cal. Supreme Court opinion *People v. Peterson* (Aug 24, 2020), Judge Hill's Order of Apr 27, 2026 (OCR'd), Exh. 1 (Doubilet), Exh. 3 (Feagin). Secondary, flagged wherever used: DA fact sheet and release, LAIP release, news, and advocacy-hosted copies of exhibits and transcripts. 84 claim entries, 83 with a verified short excerpt. Terrain sources are listed in section 5.

**Fact-check register.** These are places where a common paraphrase differs from what the ledger sources say. Each row is a ledger annotation, not a ruling.''')
a(OLD[15])
# 3 entries
a("## 3. Ledger entries: what the Nexus registers {.pb}")
a("Oasis gate column = pass 1 → pass 2 (C admit/commit, B buffer, R recycle). The topo rerun leaves every gate unchanged in pass 1 and in warm-start pass 2 (section 7), so these columns stand for the topo-placed passes too.")
a("### 3.1 Trial evidence (2004), as the 2020 opinion summarizes it"); a(relabel(OLD[19]))
a("### 3.2 Amber Frey phone and recording items"); a(OLD[21]); a(relabel(OLD[22]))
a("### 3.3 Boat, trailer and vehicles"); a(OLD[24]); a(relabel(OLD[25]))
a("### 3.4 Tarp, boat cover and umbrellas"); a(OLD[27]); a(relabel(OLD[28]))
a("### 3.5 Later scientific claims, petitions and Nexus dispositions (rulings), plus open items"); a("Ruling entries (`D.*`) are registered as dispositions: the Nexus records them but does not use them to close a contradiction. `O.*` are open items."); a(relabel(nodetable({"P", "D", "O"})))
# 4 delta reconciliation
a("## 4. Delta reconciliation register: the polar edges the mesh holds open {.pb}")
a(f"Each row is a `contradict` edge: two ledger entries the NaCl mesh must lock across opposite charge. Delta reconciliation inverts the lattice and re-stabilizes, and the register is unchanged by the inversion. **No edge is marked resolved** in any pass. That is {p2w['contradictions']} edges in every run.")
a(OLD[31])
a("**Frustrated edges (every pass, including the topo reruns):** `T.cheng` ↔ `P.feagin15`: support, where the source's agreement is only partial (one of three 2015 Feagin scenarios 'at least marginally consistent' with Cheng). `T.cement` ↔ `T.cement_workbench`: support, where the Order describes the debris differently (trailer pp. 46–47 vs workbench p. 113). These are the only two places the mesh cannot assign a consistent polarity.")
# 5 topo
a("## 5. Path-trace stage: places set on real 3-D topo-bathymetry {.pb}")
a(f'''**DEMs used (all downloaded or queried live this run; none synthetic).**

| role | dataset | resolution | datum | how obtained |
|---|---|---|---|---|
| **primary terrain + water depth** | NOAA NCEI **CUDEM** 1/9 arc-second topobathy tile `ncei19_n38x00_w122x50_2022v1` (tile file dated 2022-06-24) | 1/9″ ≈ **{DEM['res_m'][0]:.1f} m E–W × {DEM['res_m'][1]:.1f} m N–S** | NAD83 / NAVD88 metres (EPSG:5498) | full tile (213 MB) from the [NOAA Digital Coast S3 bucket]({DEM['url']}); [metadata]({DEM['meta']}). Subset {DEM['subset_bbox']} (W, S, E, N) = {DEM['subset_shape'][0]} × {DEM['subset_shape'][1]} cells, range {DEM['zmin']:.1f} to {DEM['zmax']:.1f} m |
| cross-check, water | NOAA NCEI **San Francisco Bay DEM** `san_francisco_bay_ca_navd88v2` | 1/3″ ≈ 10 m | NAVD88 | point samples via the [NCEI DEM ImageServer](https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer) (getSamples, locked to that raster) |
| cross-check, land | **USGS 3DEP** bare-earth dynamic service | best available; 1 m at most land points here | NAVD88 | point samples via the [3DEP ImageServer](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer). 3DEP is land-only: water returns ≈ 0 (hydro-flattened), so it cannot give depth |
| shoreline / names | Census TIGER AREAWATER (earlier maps); OpenStreetMap via Nominatim | — | — | place coordinates as before; Brooks Island now uses the OSM centroid (see below) |

One failure to report: one 3DEP request returned *HTTP 502 Bad Gateway*. It was retried and succeeded, and the values below are from the successful run. Heights are relative to NAVD88, a survey datum, not a tide level. Actual water depth at any moment depends on the tide, which is not modelled.''')
rows = ["| place (id) | what the source says | basis of the point | CUDEM 1/9″ (m) | 5×5-cell range (m) | NCEI SF Bay 1/3″ (m) | USGS 3DEP (m) |", "|---|---|---|---|---|---|---|"]
for k, p in P.items():
    u = p["usgs_3dep_m"]; ut = "—" if u is None else (f"{u:.2f}" + (" (water, flattened)" if abs(u) < 0.06 and p["cudem_m"] < -0.3 else ""))
    rows.append(f"| `{k}` | {p['label']} | {p['basis']} | **{p['cudem_m']:+.2f}** | {p['cudem_5x5_min']:+.2f} … {p['cudem_5x5_max']:+.2f} | {p['ncei_sfbay_m']:+.2f} | {ut} |")
a("**Sampled heights at every placed point.** CUDEM value at the native cell, with the range over the surrounding 5 × 5 cells (≈ 14 × 17 m):"); a('<div class="tw-samp" markdown="1">\n\n' + "\n".join(rows) + "\n\n</div>")
fb = TS["fishing_band"]
a(f'''**Reported fishing area.** The opinion places Peterson's reported fishing area only "near … Brooks Island", so no single point exists. I sampled a schematic band 0.9–1.6 km from the island centroid, water cells only ({fb['n_cells']:,} cells): median **{fb['median_m']:.1f} m**, 10th–90th percentile {fb['p10_m']:.1f} to {fb['p90_m']:.1f} m, deepest {fb['min_m']:.1f} m. The deepest cells are in the dredged Richmond harbor channel north-west of the island.

**Placement change from the flat maps.** The flat maps put Brooks Island at the centre of the TIGER island ring (−122.36235, 37.8978). On the DEM that point is the island's western tidal spit (−0.09 m). The topo run uses the OSM centroid (+34.2 m), which is on the island itself; the island's DEM high point is +48.6 m. Cheng's anchor, "between Brooks Island and Berkeley Marina", is drawn as the midpoint of the south tip and the marina (schematic).''')
rows = ["| schematic path | how it is drawn (from the source description) | length (km) | DEM along path: min / median / max (m) |", "|---|---|---|---|"]
for k, v in TS["paths"].items(): rows.append(f"| `{k}` | {v['label']} | {v['length_km']:.2f} | {v['zmin']:.1f} / {v['zmedian']:.1f} / {v['zmax']:.1f} |")
a("**Schematic paths, with heights sampled from the DEM along each one (60 samples per path; no currents computed).**"); a("\n".join(rows))
a(f"<figure><img src='peterson_pass/maps/fig_topo3d_views.png' class='wide' alt='3-D topo views'><figcaption class='caption'>3-D topo map 1 · <code>{FP}fig_topo3d_views.png</code>. Real CUDEM surface (rendered at ≈ 22–27 m from the 1/9″ grid) in four views: SW oblique, NW oblique and near-plan at <b>vertical exaggeration 10×</b>; low view from the south at <b>25×</b> with land clipped at 40 m. Each sourced place sits on a drop pin from its sampled DEM height (labels give the height; 'schem.' = schematic point). Paths are draped at their DEM-sampled heights. Dotted ring = schematic fishing band. Axes in km, UTM 10N.</figcaption></figure>")
a(f"<figure><img src='peterson_pass/maps/fig_topo3d_embayment.png' class='wide' alt='Embayment zoom'><figcaption class='caption'>3-D topo map 2 · <code>{FP}fig_topo3d_embayment.png</code>. The embayment between Berkeley Marina, Brooks Island, Albany Bulb and Point Isabel at <b>vertical exaggeration 60×</b>, land clipped at +12 m so the shallow floor reads. Two opposite views.</figcaption></figure>")
a(f"<figure><img src='peterson_pass/maps/fig_topo_profiles.png' class='wide' alt='Profiles'><figcaption class='caption'>Path profiles · <code>{FP}fig_topo_profiles.png</code>. DEM heights sampled along each schematic path. The spike at 0.5 km on the boat route is the drawn line clipping the marina breakwater (+3.8 m): the line is schematic, not a navigable track. The −12.7 m trough near the end of the Feagin loop is the dredged Richmond harbor channel.</figcaption></figure>")
# 6 overlay
a("## 6. Overlay stage: the composite map and timeline the paths ride on {.pb}")
a("These are the flat overlays from the earlier run, kept because they hold the dated events and the scientific-claim deltas. Section 5 now supersedes them for *where* things sit. In hub terms, the overlay anchors (`G.*` places, `TL.*` time windows) are Nexus entries with no claim of their own: they recombine ledger entries that share a place or a window, through neutral co-location edges.")
a(OLD[43].replace("Map 1 ·", "Flat base map (earlier) ·")); a(OLD[46]); a(OLD[47]); a(OLD[48]); a(OLD[49]); a(OLD[50]); a(OLD[51])
# 7 loop rerun
a("## 7. Recursive loop rerun with topo-placed coordinates: pass 1 and overlay pass 2 {.pb}")
te = TP["topo_edges"]
a(f'''**What topo placement can touch.** The hub reads place only through edges and lattice sites. Pass 1 is a pure ledger graph with no place, so topo placement **cannot reach it**. Pass 2 gets {len(te)} new neutral `colocated_topo` edges: every pair of Bay anchors lying within {TP['near_km']} km of each other in real UTM distance. This is labelled glue, geometry only, not a drift path: {", ".join(f"`{e['a']}`–`{e['b']}` {e['km']:.2f} km" for e in te)}. `G.brooks_area` (OSM centroid) is more than {TP['near_km']} km from every other anchor, so it gets none.''')
def hubrow(n, r): return f"| {n} | {r['iters']}; period {r['period']} | {gs(r['gates'])} | {r['n_frustrated']} | {r['mesh'][0]} / {r['mesh'][1]} / {r['mesh'][2]} | {r['nexus']} / {r['archive']} / {r['chronicles']} | {r['sponge']['final_held']} | {r['isolations']} | {r['levy_total']:.0f} | {r['maxp']:.2f} | {r['pg'][0]} / {r['pg'][1]} |"
rows = ["| run | loop turns; limit cycle | Oasis admit / buffer / recycle | frustrated edges | mesh nodes / edges / Genesis components | Nexus register / archive / Transcriber chronicles | Sponge held | relay isolations | Levy total weight | damper max pressure | PrinciplesGate mods / vetoes |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for n, r in (("pass 1T", p1), ("pass 2T warm", p2w), ("pass 2T cold", p2c), ("3-D L1T warm", l1w), ("3-D L1T cold", l1c), ("3-D L3D warm", l3w), ("3-D L3D cold", l3c)): rows.append(hubrow(n, r))
a("**Hub ledger for every topo-placed run** (all from the run logs in `peterson_pass/topo/topo_pass_result.json`; every component ran every turn on all entries):"); a('<div class="tw-hub" markdown="1">\n\n' + "\n".join(rows) + "\n\n</div>")
a(f'''- **Pass 1T:** bit-identical to pass 1 (Levy weights and gates match exactly: {p1['identical_to_pass1']}): {p1['iters']} turns, limit cycle period {p1['period']}, Oasis {gs(p1['gates'])}.
- **Pass 2T (warm start from pass 1T):** {p2w['iters']} turns, period {p2w['period']}, Oasis {gs(p2w['gates'])}. These are the same counts as pass 2, with **no gate changes**; Levy rank correlation with pass 2 is {p2w['rank_vs_pass2']:.4f}. Cold start: {p2c['iters']} turns, period {p2c['period']}, Oasis {gs(p2c['gates'])}, also with no gate changes against pass 2 cold (ρ = {p2c['rank_vs_pass2']:.4f}).
- **Reading:** the topo edges nudge the Levy weights of the recovery-shore, Cheng and Feagin anchors, but nothing crosses an Oasis threshold. The Nexus recombines exactly the same clusters.''')
# 8 mesh on terrain
a("## 8. NaCl polarity mesh in 3-D on the terrain {.pb}")
a(f'''**Lattice on real ground.** The rock-salt lattice now uses **real UTM 10N x/y in 1-km cells**, finer than the earlier 2-km cells, as its spatial grid. Bay anchors sit in the cells their DEM-placed coordinates fall in: marina {TP['cells']['G.berkeley_marina']}, Brooks Island {TP['cells']['G.brooks_area']}, Point Isabel / Laci {TP['cells']['G.laci_recovery']}, Conner mark {TP['cells']['G.conner_recovery']}, Cheng anchor {TP['cells']['G.cheng_path']}, Feagin origin (Albany Bulb) {TP['cells']['G.feagin_origin']}. Modesto (warehouse, residence) is an off-DEM column, not to scale. Non-spatial entries (rulings, expert opinions) sit in a labelled document band, and the time windows on a spine. Placement is parity-matched: each entry takes the nearest free site whose rock-salt charge equals its mesh charge from pass 2T.

- **L1T, z = time window w1…w8.** {L1['n_bonds']} lattice bonds. {L1['displaced']} entries moved to satisfy parity (mean {L1['mean_disp']:.2f} cells, max {L1['max_disp']} ≈ 2 km).
- **L3D, the depth-aware variant: z = DEM height band at the entry's anchor**, not time. Bands: 0 below −3 m · 1 −3 to −1 m · 2 −1 to +1 m · 3 +1 to +10 m · 4 above +10 m. Document band and spine keep z = time window, and they never bond to the spatial columns (an empty column separates them). {L3['n_bonds']} bonds; {L3['displaced']} entries moved (mean {L3['mean_disp']:.2f}, max {L3['max_disp']}). Bay anchor bands: Cheng anchor band 1 (−1.7 m water); marina, Point Isabel and the Conner mark band 3 (shore land); Albany Bulb and Brooks Island band 4.

| quantity | earlier 3-D L1 (2-km cells, flat) | **L1T** (1-km real grid, z = time) | **L3D** (z = depth band) |
|---|---|---|---|
| loop turns; limit cycle (warm) | {o1w['iters']}; period {o1w['period']} | {l1w['iters']}; period {l1w['period']} | {l3w['iters']}; period {l3w['period']} |
| Oasis admit / buffer / recycle (warm; cold) | {gs(o1w['gates'])}; {gs(A3['L1_parity_matched_cold']['gates'])} | {gs(l1w['gates'])}; {gs(l1c['gates'])} | {gs(l3w['gates'])}; {gs(l3c['gates'])} |
| lattice bonds | {O1['n_bonds']} | {L1['n_bonds']} | {L3['n_bonds']} |
| frustrated edges (her BFS) | {o1w['n_frustrated']} | {l1w['n_frustrated']} | {l3w['n_frustrated']} |
| frustrated short loops (≤ 6) / all | 4 / {sum(v['n'] for v in O1['loop_classes'].values())} | {L1['loops_frustrated']} / {L1['loops_n']} | {L3['loops_frustrated']} / {L3['loops_n']} |
| frustration index (upper bound) | {O1['fi_ub']} | {L1['fi_ub']} | {L3['fi_ub']} |
| frustrated unit plaquettes | 0 of {O1['loop_classes']['pure_lattice']['n']} | 0 of {L1['loop_classes']['pure_lattice'][0]} | 0 of {L3['loop_classes']['pure_lattice'][0]} |
| locked-consensus clusters (largest) | {A3['consensus']['L1']['n']} ({A3['consensus']['L1']['sizes'][0]}) | {L1['clusters_n']} ({L1['clusters_sizes'][0]}) | {L3['clusters_n']} ({L3['clusters_sizes'][0]}) |
| relay clusters; top hub (share) | {o1w['n_clusters']}; `{o1w['top_cluster'][0]}` ({o1w['top_cluster'][1]:.3f}) | {l1w['clusters']}; `{l1w['top'][0]}` ({l1w['top'][1]:.3f}) | {l3w['clusters']}; `{l3w['top'][0]}` ({l3w['top'][1]:.3f}) |
| Levy rank correlation vs earlier L1 (warm; cold) | 1 | {l1w['rank_vs_L1']:.2f}; {l1c['rank_vs_L1']:.2f} | {l3w['rank_vs_L1']:.2f}; {l3c['rank_vs_L1']:.2f} |
| Oasis gate changes vs earlier L1 (warm; cold) | — | {len(l1w['gate_changes_vs_L1'])}; {len(l1c['gate_changes_vs_L1'])} ({", ".join(f"`{x[0]}` {x[1]}→{x[2]}" for x in l1c['gate_changes_vs_L1'])}) | {len(l3w['gate_changes_vs_L1'])}; {len(l3c['gate_changes_vs_L1'])} ({", ".join(f"`{x[0]}` {x[1]}→{x[2]}" for x in l3c['gate_changes_vs_L1'])}) |
| contradict pairs lattice-adjacent / same layer (of 27) | {O1['claim_edge_geometry']['contradict']['adjacent']} / {O1['claim_edge_geometry']['contradict']['same_layer']} | {L1['geometry']['contradict']['adjacent']} / {L1['geometry']['contradict']['same_layer']} | {L3['geometry']['contradict']['adjacent']} / {L3['geometry']['contradict']['same_layer']} |

**Where the frustrated knots sit on the ground.**
- **Knot 1** (`T.cheng` ↔ `P.feagin15`, a 2-cycle) sits in the **Point Isabel / Laci-recovery column** (cell {L1['pos']['T.cheng'][:2]}) in L1T, at windows w6 and w7: directly above a shore cell at +7 m. Under L3D both fall into band 3 (shore land) and the knot is pulled 2 cells west by parity.
- **Knot 2** (the cement trio `T.cement`, `T.cement_workbench`, `T.cement_trailer`) sits in the **Modesto column, off the Bay DEM**.

Neither knot sits over water. The mesh's frustration is in the recovery-shore column and the Modesto column, not along any water path. Further frustrated loops (2 more in L1T, 7 in L3D) all pass through the cement knot via lattice bonds and add **no independent frustration** (index stays 2). The perfect lattice has no frustrated plaquettes.''')
a(f"<figure><img src='peterson_pass/maps/fig_topo_lattice_L1T.png' class='wide' alt='L1T on terrain'><figcaption class='caption'>3-D mesh on terrain 1 · <code>{FP}fig_topo_lattice_L1T.png</code>. L1T: lattice sites (orange Na +1, blue Cl −1) on the real 1-km UTM grid, with layers w1…w8 stacked above the CUDEM terrain (VE 10×, land clipped at 60 m; layer spacing is not a height). Gray = lattice bonds; magenta = frustrated knots; dotted drop lines from the anchor cells to the DEM surface.</figcaption></figure>")
a(f"<figure><img src='peterson_pass/maps/fig_topo_lattice_L3D.png' class='wide' alt='L3D on terrain'><figcaption class='caption'>3-D mesh on terrain 2 · <code>{FP}fig_topo_lattice_L3D.png</code>. L3D, the depth-aware variant: z = DEM height band of each entry's anchor (0 below −3 m … 4 above +10 m), drawn as layers above the terrain.</figcaption></figure>")
a(f"<figure><img src='peterson_pass/maps/fig_3d_L1_views.png' class='wide' alt='earlier L1'><figcaption class='caption'>Earlier 3-D mesh (flat 2-km grid), kept for comparison · <code>{FP}fig_3d_L1_views.png</code>.</figcaption></figure>")
# 9 path trace reading
cp = TS["paths"]
a("## 9. Path-trace reading: how the components move and recombine the evidence in space {.pb}")
a(f'''This is armchair tracing, not argument: these are the paths the sources describe, set on the real floor, and what the hub does with them.

1. **Launch to fishing area.** The Genesis ledger has the marina parking receipt on Dec 24 (`G.berkeley_marina`, a land point at +3.4 m). The schematic route leaves the basin through the harbor entrance (−1.7 m) and crosses {cp['boat_route']['length_km']:.1f} km of open embayment to the water off Brooks Island's south tip. Along the whole crossing the DEM is shallow: median {cp['boat_route']['zmedian']:.1f} m, deepest {cp['boat_route']['zmin']:.1f} m (NAVD88). The reported fishing band around the island has a median of {fb['median_m']:.1f} m. The Nexus registers the January marina trips and dog-search items on the same anchor; the time spine separates them into w2–w4.
2. **Cheng's path.** Cheng's anchor point, between Brooks Island and the marina, falls on a water cell at **{P['cheng_anchor']['cudem_m']:.1f} m**. His described migration to the recovery shore is {cp['cheng']['length_km']:.1f} km over a flat floor of {cp['cheng']['zmin']:.1f} to {cp['cheng']['zmax']:.1f} m: on the DEM there is no channel or ridge along that line. The path ends on the Point Isabel shore (+7.0 m at the OSM centroid; the exact recovery spot is not given). The Conner mark, about a mile from the tip and direction-only, falls on shore land at +2.5 m, {te[1]['km']:.2f} km from Point Isabel (that is the shortest topo edge).
3. **Feagin's path.** Feagin's most probable origin, around the Albany Bulb, is a land point at +13.6 m; the origin zone is the water just south of it. His counter-clockwise embayment flow, drawn from Cheng's point up the east shore and back west along the Richmond side, runs {cp['feagin']['length_km']:.1f} km at a median of {cp['feagin']['zmedian']:.1f} m. Near its end it crosses the one deep feature on any drawn path: the **dredged Richmond harbor channel (to {cp['feagin']['zmin']:.1f} m)**. It ends just off the island's north-west shore ({P['feagin_nw_brooks']['cudem_m']:.1f} m).
4. **How the mesh carries the two readings.** `T.cheng` and `P.feagin` are a contradict pair that locks across charge, so it is not frustrated. The frustration is the *partial* 2015 agreement (`P.feagin15`), and on the lattice it stacks over the recovery shore. Delta reconciliation inverts the lattice; the knot survives and nothing is resolved. Oasis admits Feagin's 2025 entry (`P.feagin`) and buffers Cheng's trial entry, his declaration and the 2015 Feagin entry in the Sponge. The Order's Feagin ruling is buffered too, and flips to admit only in the cold-start lattice runs. Admission follows salience, which is driven by recency (labelled glue): later entries rank as more novel. It is not a weighing of the two readings.
5. **Recombination in space.** In pass 2T the Nexus links the recovery shore, Albany Bulb and the Cheng anchor through short topo edges (0.9–2.3 km) into one shoreline group. Brooks Island stays on its own (more than 2.5 km from every other anchor). The Modesto column (warehouse, residence, cement, trailer, tarp and cover entries) is about 90 miles away and joins the Bay columns only through time windows and ledger edges. On the lattice, bonds fuse the locked consensus into one giant group ({L1['clusters_sizes'][0]} entries in L1T, {L3['clusters_sizes'][0]} in L3D). That is adjacency under the rock-salt rule, not agreement between sources.
6. **Depth-aware lattice.** In L3D only one Bay anchor sits in a water band: Cheng's anchor, band 1. Every sourced recovery or landing place is a shore or land cell (bands 3–4), and the fishing area is described only as "near" an island whose centroid stands 34 m high. The depth layer separates the *water-side* schematic points from the *shore-side* sourced points; the sources themselves place no evidence item at a measured depth.''')
# 10 what changed
a("## 10. What changed versus the previous runs {.pb}")
a(f'''| aspect | before (flat maps, 2-km lattice) | now (DEM-placed, 1-km real grid) |
|---|---|---|
| terrain | flat TIGER water mask; no heights | NOAA CUDEM 1/9″ topobathy surface, cross-checked against NCEI SF Bay 1/3″ and USGS 3DEP 1 m; every point and path sampled |
| Brooks Island point | TIGER ring centre (on the tidal spit, −0.09 m) | OSM centroid (+34.2 m) |
| Cheng anchor-node position | south tip (+0.8 m) | midpoint "between Brooks Island and Berkeley Marina" (−1.7 m water), schematic |
| Feagin path | arrow near the tip | counter-clockwise loop on DEM water cells, crossing the Richmond channel |
| pass 1 | {R1['iterations']} turns, period {R1['period']}, Oasis {gs(g['g3'](R1))} | identical (topo cannot reach a ledger graph without place) |
| pass 2 (warm) | {R2['P2_A_overlay_warm']['iterations']} turns, period {R2['P2_A_overlay_warm']['period']}, Oasis {gs(g['g3'](R2['P2_A_overlay_warm']))} | {p2w['iters']} turns, period {p2w['period']}, Oasis {gs(p2w['gates'])}; +{len(te)} topo edges; 0 gate changes; ρ = {p2w['rank_vs_pass2']:.3f} |
| 3-D mesh L1 (warm) | {o1w['iters']} turns, period {o1w['period']}; 2 frustrated; index 2; {A3['consensus']['L1']['n']} locked clusters | L1T {l1w['iters']} turns, period {l1w['period']}; 2 frustrated; index 2; {L1['clusters_n']} locked clusters; ρ = {l1w['rank_vs_L1']:.2f}; 0 gate changes (warm), 1 (cold: `D.order_feagin` buffer→admit) |
| Laci / Conner recovery | shared one 2-km cell | separate 1-km cells, {te[1]['km']:.2f} km apart |
| new variant | — | L3D depth-aware lattice: same 2 frustrated edges, index 2, 9 frustrated short loops (all through the cement knot) |

**The bottom line on change.** Setting the evidence on real ground changes the geometry of the trace a lot, and the hub's verdict-free state very little:
- The same two frustrated knots appear.
- The loop still ends in limit cycles.
- Oasis admits 14–18 entries and buffers about 80; nothing is recycled beyond 1–2.
- No contradiction is closed.''')
# 11 limits + paths
a("## 11. Limits, flags, open items, and file paths {.pb}")
a(f'''- **DEM limits.** CUDEM bathymetry in shallow bays merges surveys of different dates; heights are NAVD88, not tide-referenced, so the water depth at a given hour is not known. Rendering is resampled to ≈ 22–27 m, while point values are native. 3DEP gives no water depths.
- **Place limits.** Point Isabel is an OSM centroid (exact recovery spot not given); the Conner mark is direction-only; Cheng's anchor, the Feagin end point, the fishing band and all three paths are schematic. The boat route clips the marina breakwater, which shows it is not a track.
- **No drift is computed.** No current vectors, tides, winds or body behaviour; the Feagin and Cheng paths restate the sources' words. Model results in the sources (Cheng's estimate, Feagin's Delft3D) are cited, not reproduced.
- **Hub glue.** The Oasis features, the co-location, topo and lattice edges, the lattice geometry, the 1-km cell and the depth bands are mine. Warm and cold starts reach different limit cycles. BFS frustration depends on traversal order, so loop parity and the index bound are given with it.
- **Flags carried from the ledger.** Advocacy-hosted copies are flagged per entry. Unconfirmed: the appeal filing after the Apr 27, 2026 Order, the "over 300 calls" count, and DeVore's own trial statement on his data basis. Internal difference: cement debris, trailer vs workbench (the Order).
- **Never opened or included:** the exposed key in `sky-ari-ai`, and the other items Caitlyn asked to keep out.

**Files (all under `/workspace/oroboro-research/state_summary/`).**
- This PDF: `Oroboro_Peterson_PathTrace_3DTopo_2026-11-28.pdf` (+ `.md`, `.html`), built by `build_pathtrace.py`.
- Prior PDFs kept unchanged: `Oroboro_State_Summary_2026-11-28.pdf`, `Oroboro_3D_Mesh_Addendum_2026-11-28.pdf`.
- DEM and samples: `peterson_pass/topo/ncei19_n38x00_w122x50_2022v1.tif` (CUDEM tile), `topo/topo_samples.json` (all point and path samples), `topo/cudem_subset.npy` and `cudem_subset_meta.json`; code `peterson_pass/topo_dem.py`.
- Runs: `peterson_pass/topo_pass.py` → `topo/topo_pass_result.json`, `topo/topo_pass_log.txt`. `peterson_pass.py` gained an `extra=` edge option and the `colocated_topo` weight; defaults are unchanged, so pass 1 reproduces exactly.
- Figures: `peterson_pass/make_topo_figs.py` → `maps/fig_topo3d_views.png`, `fig_topo3d_embayment.png`, `fig_topo_profiles.png`, `fig_topo_lattice_L1T.png`, `fig_topo_lattice_L3D.png`. Earlier maps are reused from `maps/`.''')
a("### Appendix: full ledger register (all 100 entries with sources)"); a(OLD[62])
text = "\n\n".join(md)
out = H / "Oroboro_Peterson_PathTrace_3DTopo_2026-11-28"
out.with_suffix(".md").write_text(text)
body = markdown.markdown(text, extensions=["tables", "md_in_html", "attr_list", "sane_lists"]).replace('<h2 id="contents">', '<h2 class="notoc" id="contents">')
css = (H / "style.css").read_text() + """
@page { @top-right { content: "Oroboro path trace on 3-D topography · speculative, no verdict"; font: 8pt "Source Sans 3", sans-serif; color:#999; } }
.tw-samp th:nth-child(1){width:13%!important} .tw-samp th:nth-child(2){width:27%!important} .tw-samp th:nth-child(3){width:20%!important} .tw-samp th:nth-child(4){width:9%!important} .tw-samp th:nth-child(5){width:11%!important} .tw-samp th:nth-child(6){width:9%!important} .tw-samp th:nth-child(7){width:11%!important}
.tw-hub th { width:auto!important } .tw-hub th:nth-child(1){width:12%!important} .tw-hub table { font-size:7.2pt }
"""
out.with_suffix(".html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Oroboro Peterson path trace on 3-D topography, 2026-11-28</title><style>{css}</style><base href="file://{H}/"></head><body>{body}</body></html>')
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(out) + ".pdf", "file://" + str(out) + ".html"], check=True, capture_output=True)
print("built", len(text))
