# Oroboro ecosystem run on the Scott Peterson public record (structural, speculative)

> Repo copy of the Grok canvas Page at https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/f1df22c6-8631-4d93-8259-316d28473ddd (the Page is owner-visible; the link may require the owner to share it). Generated from the Page source by `tools/page_to_markdown.mjs`; figures are in `ecosystem/figs/` as SVG-wrapped images. All numbers come from `ecosystem/out/summary.json`.

_96 public-record observables thrown into one concurrent 3D tank at once, run to steady state across 230 seeds and configurations. It reports which groupings persist, which depend on the seed, and where traces overlap in space and time. It is structural modeling, not a finding._

> **Read this first.** Speculative structural modeling on public records only. It reaches no conclusion about guilt or innocence, names no alternative suspect, and solves nothing. Oasis salience and Levy weights are routing and bookkeeping inside the framework, not tests of truth. Binary and MIDI encodings are representational transforms, not evidence. Pop-up observables labeled SYN are synthetic placeholders, never case facts.



## Public legal status

- **Verdict and sentence:** On 12 Nov 2004 a jury convicted Scott Peterson of first-degree murder of Laci Peterson and second-degree murder of their unborn son Conner, with a multiple-murder special circumstance, and a death sentence followed.
- **Direct appeal:** On 24 Aug 2020 the California Supreme Court (People v. Peterson, S132449) affirmed the convictions and reversed the death sentence because of jury-selection errors. He was resentenced to life without parole on 8 Dec 2021.
- **Habeas, first petition:** Filed 23 Nov 2015 (S230782). An order to show cause on the Juror 7 claim issued 14 Oct 2020, and the Superior Court denied the petition on 20 Dec 2022 after a five-day evidentiary hearing.
- **Innocence Project and 2025 filings:** The Los Angeles Innocence Project took the case in 2024. A Modesto Bee report (secondary source) says it submitted a petition in a state appeals court in April 2025. A third habeas petition with 14 claims was filed on 4 Aug 2025 in San Mateo Superior Court.
- **April 2026 order:** On 27 Apr 2026 Judge Elizabeth M. Hill declined to issue an order to show cause and denied all claims as procedurally barred or lacking a prima facie showing. On 28 Apr 2026 the Innocence Project said it intends to file in a higher court. A Stanislaus County DA release of 12 May 2026 says one matter remains pending before the California Supreme Court.
- **What I could not confirm:** I found no public confirmation that the announced higher-court filing was made. A denial of a habeas petition is a legal ruling on procedure and prima facie showing; it is not a finding that the claims are true or false, and this page does not weigh them.

## How the tank was run

- **Inputs:** 96 observables: the 84 from sandbox v4 plus its 12 addendum variables (X.*), with 1,416 typed edges from the v4 generated relations, including 27 disagreement edges. The 6 place variables were dropped so that coordinates come from the wires.
- **Engine:** One synchronous tank. Each tick the NaCl mesh, Oasis gate, foragers, salience water, positions, Levy and Transcriber, homeostasis and damper, relay isolation and pop-ups all act on the same shared state. No stage order. Genesis, Nexus, Transcriber, Dictator, LevyLedger, PrinciplesGate, PolarityMesh and the sponge are the repo classes; the tank around them is new code.
- **Seed and ensemble:** Primary seed 20261128. 16 default runs use seeds 20261128 to 20261143; 19 named configurations run 4 seeds each; 8 further runs put Peterson in one tank with the Ramsey record. All 230 runs reached steady state (window-averaged partitions with Rand 0.97 or higher on three consecutive windows; mean 468 ticks for the default Peterson runs).
- **Configurable:** Every parameter is in config_default.json or on the runner.py command line: proximity threshold, Oasis commit and buffer thresholds and weights, Levy weights, movement scale, overlap distance, seed, pop-up rates. The code is in /workspace/ecosystem/ and is not published anywhere. oroboro_ecosystem.py does not exist in any repo or on the box.
- **Coordinates:** UTM offsets from Berkeley Marina, with elevation from the DEM sample file. Modesto is city-level only, about 116 km east and 24 km south of the marina. The recovery sites and the Cheng and Feagin model points are approximate points from public records. Observables with no place (rulings, statements) have no coordinate and float.

## Emergent clusters

![Co-membership matrix across the 16 default Peterson runs](../ecosystem/figs/coassoc_peterson.svg)

| Cl. | Descriptor (my label) | Members | Size | Cohesion | Worst run | Status | Mean salience | Levy base |
|---|---|---|---|---|---|---|---|---|
| C1 | Berkeley Marina and recovery region: dog and marina records, Cheng and Feagin hydrology, duct-tape/barnacle detail | T.fishing_story, T.dog_marina, T.dog_limits, T.dog_defense, T.cheng, T.bodies, T.devore, F.frey_cell_only, P.feagin, P.feagin15, P.cheng_decl, X.duct_tape, X.galloway | 13 | 0.80 | 0.52 | persistent | 0.91 | 11.0 |
| C2 | Burglary claim, truck, tarp and boat-cover items, with the 2026 order and DA nodes | T.hair, T.burglary_def, P.laci_boat, P.burglary, D.order_all, D.da, V.trailer_rings, TA.truck_dec24, TA.theory, TA.cover_boat_use, D.order_claim12 | 11 | 0.76 | 0.67 | persistent | 0.90 | 6.7 |
| C3 | Dec 24 Modesto home timeline (v4 addendum variables) with the anchor and cover items | T.anchor, TA.moved, TA.cover_gas, X.golf_plan, X.dog_1018, X.jacket_dry, X.home_timing, X.washer, X.late_fishing | 9 | 0.81 | 0.63 | persistent | 1.02 | 9.0 |
| C4 | Phone calls and recordings; boat spec; truck | T.post_actions, F.call_records, F.police_contact, F.recorder, F.nye_paris, F.jan6_admission, V.boat_spec, V.truck | 8 | 0.72 | 0.27 | seed-sensitive | 1.01 | 8.0 |
| C5 | Fetal-age claims and finance items with the 1984 and Doubilet papers | T.defense_ga, T.boat_video, T.finances_def, T.verdict, P.jeanty, P.devore_1984, P.doubilet, V.truck_sold | 8 | 0.70 | 0.31 | seed-sensitive | 0.82 | 3.6 |
| C6 | Boat purchase, first holiday and recorded admission with the Frey order | T.boat_buy, T.first_holiday, F.recorded_admission, D.order_frey, D.order_actual, TA.two_items | 6 | 0.73 | 0.43 | seed-sensitive | 0.95 | 4.1 |
| C7 | April explanation, boat stability and boat purchase | T.april_explain, T.boat_stability, T.finances, V.boat_purchase, V.boat_anchor_origin | 5 | 0.74 | 0.27 | seed-sensitive | 0.94 | 4.5 |
| C8 | Concrete, trailer and workbench with boat storage | T.cement, T.cement_trailer, T.cement_workbench, V.boat_storage | 4 | 0.80 | 0.61 | persistent | 1.15 | 4.0 |
| C9 | 2015 habeas ruling with the Doubilet and Feagin orders | P.hab2015_ruling, P.doubilet_same, D.order_doubilet, D.order_feagin | 4 | 0.96 | 0.37 | seed-sensitive | 0.70 | 0.3 |
| C10 | 2025 habeas petition, LAIP statement, appeal and claim 12 | P.hab2025, D.laip, O.appeal, P.claim12 | 4 | 0.93 | 0.80 | persistent | 0.91 | 1.4 |
| C11 | Frey lies, Maine calls, cell messages | T.frey_lies, F.maine_calls, X.cell_messages | 3 | 0.39 | none | unstable | 0.98 | 3.0 |
| C12 | Boat towed, trailer and boat | V.boat_towed, V.trailer_boat | 2 | 0.11 | none | unstable | 1.03 | 2.0 |

Clusters come from seeded Louvain on the coupling of proximity, typed agreement and shared foraging, averaged over the 16 default runs. Cohesion is the mean pairwise co-membership inside the cluster; worst run is the lowest single-run value. Persistent means cohesion 0.75 or higher and worst run 0.5 or higher; seed-sensitive means either is lower; unstable means cohesion under 0.5. Mean salience is the water level of the resonance field, in relative units, not the Oasis gate score. Levy base is the sum of base weights.

Unclustered singletons (19): T.boat_search, T.marina_trips, T.no_forced, T.clothing, F.nov19_records, F.wiretap, F.motive_closing, F.advocacy_claim, P.hab2015, P.devore_leaf, O.no_data, V.boat_reg_defense, V.concrete_defense, V.jan_vehicles, V.mercedes, TA.cover_tests, X.dec23_call, X.marina_receipt, X.frey_met. Id prefixes follow the v4 sandbox: T trial record, F phone and Frey records, P post-conviction papers, D court order and statements, V video and exhibit quotes, TA trial-argument items, O open items, X addendum variables.

Gate fractions averaged over runs: commit 1.2%, buffer 95.7%, recycle 3.1%. Only T.cement_workbench commits consistently. T.boat_search recycles in 60% of runs, T.anchor in 45%, T.boat_buy in 38% and T.frey_lies in 37%.

## Stability across seeds and configurations

![Rand index of each configuration's consensus partition against the default, Ramsey and Peterson](../ecosystem/figs/stability.svg)

| Configuration | Rand vs default | Clusters | Default clusters preserved |
|---|---|---|---|
| noprox (no space-time proximity channel) | 0.94 | 8 | 2 of 12 |
| oasis0.75 (commit threshold 0.75) | 0.96 | 11 | 4 of 12 |
| w_tension (tension-heavy Oasis weights) | 0.96 | 11 | 5 of 12 |
| noling (no binary-condensation channel) | 0.96 | 10 | 6 of 12 |
| rs0.5 (half the space scale) | 0.97 | 11 | 7 of 12 |
| tau0.5 (half the time scale) | 0.98 | 11 | 9 of 12 |
| prox0.4 / prox0.6 (proximity threshold) | 0.96 / 0.97 | 9 / 13 | 11 / 10 of 12 |
| move0.5 / move2 (movement scale) | 0.98 / 0.97 | 10 / 9 | 11 / 10 of 12 |
| buf0.35 (buffer fraction) | 0.98 | 10 | 11 of 12 |
| oasis0.55 (commit threshold 0.55) | 0.99 | 10 | 11 of 12 |
| levy_flat / levy_colx2 (Levy weights) | 0.97 / 0.99 | 8 / 11 | 11 / 10 of 12 |
| rs2 / tau2 (double scales) | 0.97 / 0.98 | 9 / 9 | 10 / 11 of 12 |
| nofish (no foragers) | 0.99 | 11 | 11 of 12 |
| nopopups / popups_heavy | 0.99 / 0.98 | 11 / 11 | 11 / 10 of 12 |

Across seeds, five clusters persist (C1, C2, C3, C8, C10) and five are seed-sensitive in their membership (C4, C5, C6, C7, C9); C11 and C12 are unstable. Across configurations the partition is steady at Rand 0.94 or higher, but removing the space-time proximity channel, the linguistic channel or using tension-heavy weights keeps only 2 to 6 of the 12 clusters, and a 0.75 commit threshold keeps 4. Removing the foragers or the pop-ups hardly changes the partition, so pop-ups perturb positions and Levy totals more than structure.

## Locks, frustration and Levy

| Contested pair (sample of 27) | What the record says | Mesh | resolved_by |
|---|---|---|---|
| T.devore vs P.doubilet | Dec 23 average age vs a Dec 28 to Jan 5 reading (Order, Exh. 1) | locked | [] |
| T.cheng vs P.feagin | Anchor point 'unlikely'; origin near Albany Bulb (Exh. 3; Order) | locked | [] |
| T.burglary_def vs T.no_forced | Defense burglary theory vs no forced entry (opinion) | locked | [] |
| T.dog_marina vs T.dog_defense | One dog alerted; another found no trail at the same marina on Dec 28 (opinion) | locked | [] |
| T.cement_trailer vs T.cement_workbench | Order names different matching sources (flatbed trailer vs workbench) | locked | [] |
| TA.two_items vs TA.truck_dec24 | Cover plus blue tarp (Order) vs one tarp (opinion) | locked | [] |
| V.boat_reg_defense vs T.boat_buy | Defense-side 'filed with the DMV' vs opinion 'never registered'; unreconciled | locked | [] |
| D.order_all vs P.hab2025 | Order denies all claims, no order to show cause | locked | [] |
| D.laip vs D.order_all | LAIP disagrees with the order | locked | [] |
| P.hab2015_ruling vs P.jeanty | Earlier ruling rejected the fetal-age claim the Jeanty declaration supported | locked | [] |
| P.hab2015_ruling vs P.feagin15 | Earlier ruling rejected the hydrology claim the Feagin declaration supported | locked | [] |
| TA.cover_tests vs TA.cover_boat_use | No blood, urine or feces on the cover (Order recites it as trial evidence) | locked | [] |

All 27 contested pairs lock in all 16 default runs, meaning the opposite poles can be held consistently across the graph, and none is resolved by a clear-kind node. Locked is not resolved: the pairs record competing statements and rulings that the record does not reconcile. Only three typed support edges stay frustrated in every run: T.cheng with P.feagin15, T.cement with T.cement_workbench, and T.cement_trailer with T.cement_workbench. They are agreement ties that sit against a contested pair, so the mesh cannot satisfy both. The frustrated fraction of all edges is 3.9%.

| Quantity | Value over the 16 default runs |
|---|---|
| Levy total | 14,064 mean, 2,505 sd (per run: ledger of weights on every bite and chronicle entry) |
| Transcriber | 750 chronicle entries per run on average, 400 of them critical (colonize or exit kinds) |
| Homeostasis H | 0.98 at steady state |
| Sponge | Levy inflow 14,064 with 0 spill; load inflow 619 with 535 spilled |
| Emergent live bonds | 9 pairs that were not typed edges but became ripe through repeated co-foraging (for example D.order_doubilet with D.laip, and P.devore_1984 with P.doubilet), each seen in 1 to 5 runs |

## Space and time

![Berkeley Marina area map with trace waypoints and steady-state cluster positions](../ecosystem/figs/peterson_map.svg)

![Plan view of steady-state positions in kilometres from the marina, whole extent and Modesto zoom](../ecosystem/figs/peterson_plan.svg)

The map is the Bay side: waypoints are diamonds, filled dots are placed observables colored by cluster. Observables with no place (rulings, statements, expert papers) float, and the line of dots between the two regions in the plan view is where the tank settles them under the pull of both sides. Their positions are interaction results, not locations.

| Track A | Track B | Time relation | Tank co-membership | Reading |
|---|---|---|---|---|
| Scott Peterson at the marina (parking receipt entry 12:54 pm, Dec 24) | Cheng drift-model anchor point, 2.2 km away | same day; model point is inferred | 0.54 | The model point is an assumption inside the expert analysis. The geometry says the receipt location and the model's anchor are in the same small patch, not that anything occurred there. |
| Boat at the marina (trial statement that he went to fish, Dec 24) | Cheng drift-model anchor point, 2.2 km away | same day; model point is inferred | 0.54 | Same geometry as the row above. |
| Scott Peterson in Modesto (Dec 24 evening, with a detective at the warehouse) | Laci Peterson in Modesto (reported missing Dec 24) | same day, hour not used for Laci | 0.64 | Same city, same day; city-level coordinates only, so no finer reading is possible. |
| Scott Peterson in Modesto | Boat-cover concrete debris (Modesto, window Dec 24 to 28) | same day window | 0.66 | Debris is listed in the Order; its time is a window. |
| Laci Peterson in Modesto (Dec 24) | Truck with umbrellas and a tarp (Modesto, Dec 24 evening) | same day | 0.64 | From the 2020 opinion and warrant summaries. |
| Laci Peterson in Modesto (Dec 24) | Boat at the Modesto warehouse (window Dec 9 to 24) | same day window | 0.04 | Both in Modesto, but no observable links them and the tank keeps them apart. |
| Laci Peterson in Modesto (Dec 24) | Boat-cover concrete debris (Modesto) | same day window | 0.02 | Same: co-located in the city, unlinked in the record graph. |

Overlap rule: different tracks, within 2.5 km and within one day. 17 overlaps were found, 7 with no typed link between their evidence nodes, and 8 tight (day precision or better). Doubling or halving the distance and time gives 15 to 22. The Cheng and Feagin model points, 1.2 km apart, overlap but are linked in the record.

| Geometry check | Value |
|---|---|
| Berkeley Marina to Modesto, straight line | about 118 km (city-level point for Modesto; no street addresses used) |
| 12:54 pm | Berkeley Marina parking receipt shows entry (addendum variable X.marina_receipt) |
| 4:05 pm and 5:30 pm | Neighbors reported the truck absent at 4:05 pm and back at the home by 5:30 pm (X.home_timing) |
| Cheng anchor to marina | about 2.2 km; Cheng and Feagin model points about 1.2 km apart |
| Scope | Distances and stated times only. No travel-time model, no route, no conclusion about movements. |

| Observable | Cluster | Anchor km (E, N) | Final km (E, N) | Displacement km |
|---|---|---|---|---|
| T.dog_marina | C1 | 0.00, 0.00 | 0.67, 0.20 | 0.70 |
| T.cheng | C1 | -1.89, 3.24 | -1.79, 3.11 | 0.16 |
| P.feagin | C1 | -1.07, 3.57 | 0.10, 3.29 | 1.19 |
| X.marina_receipt | single | 0.00, 0.00 | 0.87, -0.08 | 0.87 |
| V.boat_towed | C12 | 0.00, 0.00 | 3.07, -0.57 | 3.13 |
| T.anchor | C3 | 115.97, -23.72 | 115.11, -23.50 | 0.89 |
| X.home_timing | C3 | 115.97, -23.72 | 115.68, -23.68 | 0.30 |
| T.hair | C2 | 115.97, -23.72 | 113.97, -23.27 | 2.05 |
| T.cement_workbench | C8 | 115.97, -23.72 | 113.48, -23.18 | 2.55 |
| V.boat_storage | C8 | anchored | see note | 5.12 |
| T.frey_lies (placeless) | C11 | none | 45.41, -7.98 | 3.63 |
| P.jeanty (placeless) | C5 | none | 37.90, -6.29 | 3.57 |
| P.hab2025 (placeless) | C10 | none | 41.84, -7.09 | 3.72 |
| D.laip (placeless) | C10 | none | 40.58, -6.75 | 3.71 |
| O.appeal (placeless) | C10 | none | 40.64, -6.82 | 3.89 |

Anchored nodes sit near their coordinates (median displacement 0.99 km); for placeless nodes the last column is the spread of the final position across runs (median 3.72 km). Anchors are springs, not constraints, so typed ties can pull a node up to a few kilometres.

## MIDI evaluation

![MIDI encoding of the Peterson observables: pitch against onset, colored by velocity](../ecosystem/figs/midi_peterson.svg)

> **Representational transform.** Rule: velocity = min(127, round(127 x salience / 90th-percentile salience)); pitch = 36 + min(59, round(distance from the marina / 2 km)); onset = rank of event-time start; a chord is a 3-day time bin. The Paradox Engine's capture rule (val above 75) and the 0.45 fountain scale come from the oroboro-os docs; the repo gives note-to-temperature only by rank. This encoding does not discriminate: velocities fall in the top two bins, so 96 of 96 observables are captured and pitch saturates at 95 beyond 118 km.

| Time bin | Notes | Period | Velocity sum | Observables |
|---|---|---|---|---|
| 4190 | 18 | about mid-2004 (trial period) | 2,087 | T.hair, T.fishing_story, T.april_explain, T.defense_ga, T.burglary_def, T.no_forced, T.clothing, T.boat_stability, T.boat_video, T.finances, T.finances_def, F.call_records, F.wiretap, V.boat_anchor_origin |
| 6856 | 13 | 2026 order period | 1,388 | T.cement_trailer, T.cement_workbench, F.recorded_admission, D.order_frey, P.doubilet_same, D.order_all, D.order_doubilet, D.order_feagin, D.order_actual, V.boat_towed, TA.two_items, TA.cover_boat_use, D.order_claim12 |
| 4015 | 9 | Dec 24, 2002 (3-day bin) | 1,116 | T.anchor, TA.truck_dec24, X.dog_1018, X.marina_receipt, X.jacket_dry, X.cell_messages, X.home_timing, X.washer, X.late_fishing |
| 6768 | 8 | 2025 petition period | 875 | P.devore_1984, P.doubilet, P.devore_leaf, P.feagin, P.laci_boat, P.burglary, P.hab2025, P.claim12 |

The chords are time bins and so group by period, not by meaning: the 2004 trial, the 2026 order, Dec 24, 2002 and the 2025 petition. Capture and commit overlap only on T.cement_workbench. Total ATP is 3,630 and the largest fountain height is 57.15 m (velocity 127). The MIDI files are out/midi/peterson_ecosystem.mid and ramsey_ecosystem.mid. Nothing here is evidence.

## Binary condensation of the quotes

> **Rule.** Each verbatim quote becomes an 8-bit UTF-8 bit string B. Condensation is DEFLATE level 9: rho_Z = compressed bits / |B|. LZn is the Lempel-Ziv 1976 phrase count c times log2|B| divided by |B|. NCD between two quotes is (Z(xy) minus the smaller Z) divided by the larger Z. These measure surface repetition and similarity of form. They do not measure meaning, truth, authorship or intent.

| Role | Quotes | Characters | rho_Z | LZn |
|---|---|---|---|---|
| record (quotes from the record) | 60 | 3,617 | 0.489 | 0.516 |
| challenge (claims and challenges) | 23 | 1,285 | 0.565 | 0.622 |
| disposition (rulings) | 8 | 498 | 0.606 | 0.669 |
| party (statements) | 2 | short | 0.832 | short |
| context | 1 | 115 | 0.835 | 0.867 |
| open | 1 | short | 1.065 | short |

Compressibility rises as text gets shorter (overhead), so the small groups are not comparable to the 60 record quotes. Only the record, challenge and disposition rows are long enough to read at all, and the difference among them is a length and vocabulary effect.

| Nearest quote pairs by NCD | NCD | Tank co-membership |
|---|---|---|
| T.dog_limits and P.claim12 | 0.424 | 0.00 |
| T.no_forced and V.boat_storage | 0.449 | 0.02 |
| P.jeanty and P.doubilet_same | 0.474 | 0.22 |
| T.frey_lies and T.first_holiday | 0.475 | 0.11 |
| P.hab2015_ruling and O.appeal | 0.486 | 0.31 |
| F.maine_calls and X.dog_1018 | 0.500 | 0.00 |

The quotes most alike in form are mostly not together in the tank. Cutting the NCD tree to 13 groups agrees only weakly with the ecosystem partition (Rand 0.33; no chance correction computed). Form similarity and record structure are different things here.

## Pop-up log

Every pop-up of every run is saved in out/popup_logs.json. Across the 16 default Peterson runs: 49 synthetic observables, 94 charge flips, 84 linguistic snippets and 34 seed perturbations, 16.3 per run. 57% of synthetic observables ended attached to a real cluster, which is by construction because each is wired to one to three real nodes. The log for the primary seed 20261128 follows. SYN nodes and snippets are synthetic placeholders and are not case facts.

| Tick | Type | Detail |
|---|---|---|
| 17 | new observable | SYN.001 [detach] 'harbor meadow window sable'; linked to P.devore_1984 (contradict) |
| 29 | charge flip | T.boat_search, charge inverted until tick 69 |
| 30 | charge flip | T.cement_trailer, charge inverted until tick 70 |
| 48 | seed perturbation | RNG re-seeded (1445604601); 5 floaters jolted: T.first_holiday, F.maine_calls, F.recorded_admission, D.order_all, V.truck_sold |
| 64 | linguistic snippet | 'ribbon ledger harbor umber delta paper umber violet': 408 bits, rho_Z 1.000, LZn 0.850; nearest T.no_forced, NCD 0.549 |
| 77 | new observable | SYN.002 [exit] 'ledger meadow anchor lattice'; linked to T.finances (support), D.order_frey (contradict) |
| 116 | linguistic snippet | 'ribbon nickel pebble ember orchid': 264 bits, rho_Z 1.242; nearest V.boat_storage, NCD 0.521 |
| 138 | new observable | SYN.003 [detach] 'violet meadow kelp ledger'; linked to P.hab2015_ruling (support), T.cheng (support) |
| 138 | seed perturbation | RNG re-seeded (2135974483); 7 floaters jolted: T.april_explain, P.devore_1984, O.appeal, V.mercedes, V.truck_sold, X.dec23_call, X.cell_messages |
| 165 | charge flip | T.dog_defense, charge inverted until tick 205 |
| 174 | linguistic snippet | 'gable zephyr harbor willow river umber cobalt pebble lattice': 480 bits, rho_Z 1.033; nearest D.order_doubilet, NCD 0.548 |
| 190 | charge flip | P.hab2015_ruling, charge inverted until tick 230 |
| 222 | new observable | SYN.004 [colonize] 'harbor signal russet quartz'; linked to V.concrete_defense (support) |
| 224 | linguistic snippet | 'nickel orchid anchor lantern cobalt tundra lantern quartz': 456 bits, rho_Z 1.000; nearest T.first_holiday, NCD 0.544 |
| 234 | new observable | SYN.005 [colonize] 'gable sable xenon paper'; linked to T.cement_trailer (same_lever) |
| 237 | linguistic snippet | 'harbor quartz ledger river kelp': 248 bits, rho_Z 1.194; nearest V.boat_storage, NCD 0.646 |
| 280 | linguistic snippet | 'sable indigo cobalt violet paper window paper': 360 bits, rho_Z 1.044; nearest V.boat_storage, NCD 0.562 |
| 298 | linguistic snippet | 'anchor yarrow russet sable harbor': 264 bits, rho_Z 1.242; nearest V.boat_storage, NCD 0.542 |
| 300 | charge flip | P.devore_leaf, charge inverted until tick 340 |

## Difference from the sequential pass and the shared tank

- Sequential pass (variant with role kinds): 30 clusters. Ecosystem: 12 clusters plus 19 singletons. Agreement Rand 0.88 over the 84 common nodes; 34 nodes changed group.
- The sequential commits were T.cement_workbench, P.feagin, TA.two_items and TA.cover_boat_use. The ecosystem commits only T.cement_workbench.
- Concurrency merges the many small sequential groups into larger patches shaped by space and time: the Dec 24 Modesto group (C3), the marina region group (C1), and the 2025 litigation group (C10) appear as units that the sequential pass spread across stages.
- Shared tank with the Ramsey record (8 runs, labeled purely structural): 0 cross-case co-membership pairs and no mixed cluster. Peterson's partition keeps Rand 0.90 against its solo runs. Gates shift (recycle 26% in the shared tank against 3% solo) only through shared foragers and homeostasis. The two cases have no linking edges, so no cross-case structure is found, as expected.

## Limits and sources not accessed

- Public data only. Not accessed: the trial transcript, sealed material, and any filing after the dates above.
- The appeal status after the April 2026 order is unconfirmed. The April 2025 filing is from a secondary report.
- Modesto and the model points are city-level or approximate; coordinates are positions in a model, not claims about where anyone was.
- Typed edges, role kinds and place assignments are my construction from the v4 sandbox; results depend on them, as the configuration sweep shows.
- Pop-up attachment is by construction. MIDI velocity and capture do not discriminate here. Binary measures surface form only.
- This is a model of a real case with a living person and a deceased woman and child. It makes no claim about what happened.
