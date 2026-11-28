# Oroboro ecosystem run on the JonBenét Ramsey public record

> Repo copy of the Grok canvas Page at https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/4b96b5ac-9f76-4648-9368-e3543a565705 (the Page is owner-visible; the link may require the owner to share it). Generated from the Page source by `tools/page_to_markdown.mjs`; figures are in `ecosystem/figs/` as SVG-wrapped images. All numbers come from `ecosystem/out/summary.json`. The earlier passes are in [SEQUENTIAL_APPENDIX.md](SEQUENTIAL_APPENDIX.md).

_The public record, 87 observables plus the 31 sentences of the ransom note, thrown into one concurrent 3D tank at once and run to steady state over 230 seeds and configurations. It reports which groupings persist, where traces overlap in space and time, and what locks or stays contradicted. The earlier sequential pass is kept as a collapsed appendix. Speculative modeling, not a finding._

> **Read this first.** Speculative modeling on public records only. No class is favored, no person is identified as responsible, and nothing here is a conclusion about guilt. Oasis salience and Levy weights are routing and bookkeeping inside the framework, not tests of truth. JonBenét Ramsey was six when she was killed in Boulder, Colorado, on 25 to 26 December 1996. The case remains an open homicide.



## How the tank works

Nothing runs in stages. All 118 items (87 observables, 31 note sentences) enter the tank together and every component acts on the shared state on every tick until the partition stops changing. Primary seed 20261128, then 16 default seeds, 19 named configurations at 4 seeds each, and 8 runs in a shared tank with the Peterson record, 230 runs in all. Peterson has its own Page: https://cursor.com/canvas/store-769d6fe5-af03-4d1f-9e5b-cad2b9a24cc0/f1df22c6-8631-4d93-8259-316d28473ddd

Flow: **Observables** (facts, statements, objects, timelines, note sentences) -> **Coordinates** (floor plan rooms, event times) -> **Binary condensation** (NCD between texts) -> **Water** (salience diffusion) -> **Plants** (NaCl mesh and live bonds) -> **Fish** (Oasis foragers, Transcriber) -> **Cleaner fish** (relay isolate and recombine) -> **Sponge and temperature** (Levy, load, homeostasis) -> **MIDI read-out** (evaluation only)

Links: space->obs [anchor springs]; lang->obs [text springs]; obs->water [sources]; obs->plants [typed edges]; water->fish [appetite]; fish->water [bites add salience]; fish->plants [co-bites ripen bonds]; plants->fish [lock changes appetite]; relay->water [quarantine]; fish->sponge [Levy and heat]; sponge->plants [temperature]; obs->midi

| Component | Repo code actually used | Role in the tank |
|---|---|---|
| Genesis, Nexus | oro_native Genesis and Nexus | Registry and telemetry; mirror index for every item |
| Transcriber, Dictator | oro_native Transcriber and Dictator | Each fish bite is chronicled; critical kinds are colonize and exit |
| Levy | LevyLedger with the repo weights | Ledger of weight on every chronicle entry |
| NaCl polarity mesh | oro_mesh PolarityMesh | Recomputed every tick on typed edges plus ripe live bonds; locked versus frustrated |
| Oasis | params.json weights and threshold; PrinciplesGate | Gate each item commit, buffer or recycle every tick; the score is the fish's appetite |
| Sponge, homeostasis, damper | BookkeepingSponge, make_env, damper | Absorb Levy, heat and load; temperature of the tank |
| Cleaner fish | relay driver and oroboro-core | Isolates the most drifted patch and cuts its exchange |
| Space and time | New: floor-plan coordinates and event times | Distance is sqrt(dx^2 + dy^2 + dz^2 + (gap / 30 min)^2) in units of 4 m; each item is anchored by a spring to its room |
| Language to math | New: ling.py | Quote text to bits, condensed; NCD between texts sets a text spring to the two nearest texts |
| Pop-ups | New | Synthetic observables, charge flips, snippets and re-seeds during the run |

| Parameter | Default | Meaning |
|---|---|---|
| seed | 20261128 | Primary seed; ensemble seeds are 20261128 + k |
| proximity_threshold | 0.50 | Coupling above which two nodes count as co-members |
| oasis_threshold, buffer_fraction | 0.65, 0.50 | Commit threshold; buffer starts at 0.50 of it (repo valuation_threshold) |
| oasis_weights | 0.30, 0.25, 0.25, 0.20 | Novelty, tension, coherence, resonance (repo params.json); tension-heavy set swaps in under load |
| levy_weights | clear 1, detach 7, fail 2, colonize 14, exit 4, extract 4 | Repo LevyLedger weights |
| movement_scale | 1.0 | Multiplies forager speed and step size |
| overlap_distance, overlap_tau | 3 m, 10 min (Ramsey); 2.5 km, 1 day (Peterson) | Trace overlap rule; null means the case default |
| rs_scale, tau_scale | 1.0, 1.0 | Scale the space unit (4 m) and time unit (30 min) of the space-time distance |
| spring_cap | 1.0 | Largest stretch (in space units) a spring can pull |
| anchor_k, k_agree, k_oppose, k_ling, k_chron, k_time | 2.0, 0.5, 0.1, 0.3, 0.15, 0.04 | Springs: anchor, agreement, contradiction, linguistic, chronicle, time affinity |
| pop-up rates | p_obs 0.012, p_flip 0.02, p_snip 0.02, p_reseed 0.006 per tick | Active until tick 300; flip_duration 40 ticks |
| switches | use_fish, use_prox, use_ling, use_relay, popups | Each channel can be turned off; the 19 named variants flip these and the values above |

Every parameter is in config_default.json or set on the command line of runner.py (for example --set with a JSON object that holds proximity_threshold, or --seed 7). The code is in /workspace/ecosystem/ and is not published. A file called oroboro_ecosystem.py does not exist in any cloned repo or on the box, so the tank is new code around the repo classes. Clusters are seeded Louvain on the coupling of proximity, typed agreement and shared foraging, averaged over runs. Steady state means window-averaged partitions agree at Rand 0.97 or higher on three consecutive windows (default runs: all 16 reached it, mean 457 ticks).

## Emergent clusters

![Co-membership matrix across the 16 default Ramsey runs](../ecosystem/figs/coassoc_ramsey.svg)

| Cl. | Descriptor (my label) | Members | Size | Cohesion | Worst run | Status | Mean salience | Levy base | Centroid x, y, z (m) |
|---|---|---|---|---|---|---|---|---|---|
| C1 | Note-text patch: all 31 note sentences with the length, amount, film, dialect and no-print items and S.read | N.01 to N.31, L.long, L.amt, L.film, L.south, L.noprint, S.read | 37 | 0.79 | 0.54 | persistent | 0.34 | 46.7 | 17.5, -5.8, 0.0 |
| C2 | Cellar, body and discovery patch: ligature materials, items on the body, discovery timeline, injuries | O.brush, O.cord, O.tapecord, O.gown, O.blanket, O.shoe, O.palm, O.items, O.bed, T.open, T.french, T.white, T.found, T.handled, T.rigor, F.cod, F.skull, F.order, F.lig, F.genital, F.pine, F.stun, F.clothes, P.light, C.proc | 25 | 0.89 | 0.79 | persistent | 0.61 | 216.1 | 30.2, -20.4, -1.8 |
| C3 | Kitchen and note-night patch: pad, pen, flashlight, bowl, garland, the note and 911 timeline, entry control, early statements | O.pad, O.pen, O.false, O.flash, O.bowl, O.bowlprint, O.garland, T.note, T.noteloc, T.911, T.nocall, T.scream, L.six, P.noforce, P.locked, P.pry, S.pine, S.burke, S.audio | 19 | 0.78 | 0.69 | persistent | 0.58 | 114.1 | 20.4, -10.2, 0.2 |
| C4 | Unknown-DNA lineage and legal-position patch | T.last, F.codis, F.bode, F.lacy, F.multi, F.retest, S.clothes, S.same, S.int, S.deny, J.gj, J.lacy, J.wolf, J.open, C.std, C.file | 16 | 0.82 | 0.66 | persistent | 0.65 | 122.6 | 27.6, -19.1, -1.3 |
| C5 | Window group | T.j10, P.win, P.well, P.winold, P.web | 5 | 1.00 | 1.00 | persistent | 0.63 | 46.1 | 18.9, -14.6, -1.7 |

Cohesion is the mean pairwise co-membership inside the cluster over the 16 default runs; worst run is the lowest single-run value. Persistent means cohesion 0.75 or higher and worst run 0.5 or higher. Mean salience is the water level of the resonance field in relative units, not the Oasis gate score. Levy base is the sum of base weights. Centroids are in schematic metres: x east, y north, z floor height (basement near -3 m).

Sixteen items stay unclustered in every run: O.tapebuy, T.kid, T.burke, F.uw, F.nail, L.text, L.cbi, L.know, L.house, P.latch, P.layout, P.porch, P.keys, P.heard, J.later, C.people. Ten of them recycle in every run (T.kid, T.burke, F.uw, L.text, L.know, L.house, P.porch, P.keys, P.heard, C.people), and P.latch and P.layout recycle in about 80% of runs. The whole-note node L.text recycles and sits outside every cluster, while its 31 sentences form the largest patch: in the tank the parts out-weigh the whole.

Gate fractions averaged over runs: commit 1.8%, buffer 83.1%, recycle 15.1%. Only P.pry commits in most runs. Eleven live bonds ripened that were not typed edges, most often among the note-text details (L.film with L.noprint in 10 of 16 runs, L.amt with L.noprint in 8, L.amt with L.film in 2) and, in 2 to 3 runs, T.noteloc with L.amt, L.noprint and L.film.

## Stability across seeds and configurations

![Rand index of each configuration's consensus partition against the default, Ramsey and Peterson](../ecosystem/figs/stability.svg)

| Configuration | Rand vs default | Clusters | Default clusters preserved |
|---|---|---|---|
| noprox (no space-time proximity) | 0.83 | 8 | 2 of 5 |
| oasis0.75 (commit threshold 0.75) | 0.85 | 6 | 2 of 5 |
| w_tension (tension-heavy weights) | 0.85 | 5 | 2 of 5 |
| rs2 (double space scale) | 0.92 | 5 | 5 of 5 |
| rs0.5 (half space scale) | 0.94 | 6 | 4 of 5 |
| nofish (no foragers) | 0.95 | 5 | 5 of 5 |
| prox0.4 | 0.96 | 5 | 5 of 5 |
| buf0.35 (buffer fraction) | 0.97 | 5 | 5 of 5 |
| oasis0.55 (commit threshold 0.55) | 0.98 | 5 | 5 of 5 |
| move2 / levy_colx2 / popups_heavy | 0.99 each | 6 / 7 / 6 | 5 of 5 |
| move0.5 / tau0.5 / nopopups | 0.99 each | 6 / 6 / 6 | 5 of 5 |
| prox0.6 | 1.00 | 6 | 5 of 5 |
| noling / levy_flat / tau2 | 1.00 each | 5 / 5 / 5 | 5 of 5 |

All five clusters are persistent across the 16 seeds. The sensitivity is to configuration, not seed: with no space-time proximity, a 0.75 commit threshold or tension-heavy Oasis weights, only 2 of 5 clusters survive. Removing the foragers, the linguistic channel, the Levy weights or the pop-ups changes almost nothing in the partition, so those mostly act on Levy totals and positions. Within the default 16 runs, the largest patch (C1) is the least cohesive in its worst run (0.54) and the window group (C5) never changes.

## Locks, frustration and Levy

| Contradiction | Lock fraction | Status over 16 runs | resolved_by | Conflict |
|---|---|---|---|---|
| P.locked vs P.win | 0.00 | frustrated | [] | All windows locked vs the 10:00 sighting of a partly open window |
| L.six vs L.cbi | 0.00 | frustrated | [] | Six examiners vs CBI on the note's writer; exemplars incomplete |
| T.white vs T.911 | 0.00 | frustrated | [] | Friend's arrival about 06:00 vs 07:13 |
| S.read vs T.note | 0.00 | frustrated | [] | Note read whole vs only the first lines |
| S.clothes vs F.clothes | 0.06 | frustrated | [] | Last-seen clothing vs the top on the body |
| S.burke vs S.audio | 0.06 | frustrated | [] | Burke asleep vs an enhanced-audio claim outside the released record |
| J.lacy vs J.later | 0.25 | frustrated | [] | 2008 not-suspects letter vs later officials' statements |
| F.bode vs F.lacy | 0.81 | toggles with the seed | [] | Lab mixtures vs the DA's profile reading |
| F.lacy vs F.multi | 0.81 | toggles with the seed | [] | DA's single-profile reading vs expert review of further contributors |
| T.noteloc vs T.note | 0.88 | toggles with the seed | [] | Note on the floor vs on the bottom step |
| S.pine vs F.pine | 1.00 | locked | [] | No recalled pineapple vs fruit material found |
| P.noforce vs P.pry; P.noforce vs P.well; P.well vs P.winold; P.light vs P.noforce | 1.00 | locked | [] | The entry and window conflicts |
| O.tapecord vs O.brush | 1.00 | locked | [] | Ligature components with different traced origins |
| F.stun vs F.cod | 1.00 | locked | [] | A stun-gun reading vs a report that names no instrument |
| J.wolf vs J.gj | 1.00 | locked | [C.std] | Resolved only in the sense that the standards differ |
| T.kid vs F.cod; F.uw vs F.codis | 1.00 | locked (supersede) | n/a | Older framing replaced by a later record |

Lock fraction is the share of runs in which the opposite poles can be held consistently across the graph. Seven contradictions are frustrated in most runs, three toggle with the seed, and the rest lock. Locked is not resolved: all but J.wolf against J.gj carry resolved_by: [], and that one is resolved only because the standards differ. Ecosystem against the sequential pass: 6 of the 8 sequentially frustrated contradictions stay frustrated here (L.six with L.cbi, T.white with T.911, S.read with T.note, S.clothes with F.clothes, S.burke with S.audio, J.lacy with J.later); P.noforce with P.pry and F.stun with F.cod lock here instead; P.locked with P.win is frustrated here only.

Typed support edges frustrated in most runs: F.stun with F.skull, O.shoe with P.well, T.white with P.light, P.win with P.well, P.pry with P.locked, O.bowl with F.pine, O.flash with F.skull, F.genital with O.brush and F.codis with J.lacy (all 0.00), then T.rigor with F.order (0.06), O.gown with O.blanket (0.12), F.codis with F.lacy (0.20 to 0.25), O.cord with F.lig and O.bed with O.cord (0.25), F.retest with F.multi (0.31) and F.retest with F.codis (0.38). The frustrated fraction of all edges is 16.0%.

| Quantity | Value over the 16 default runs |
|---|---|
| Levy total | 10,357 mean, 1,514 sd, range 6,616 to 14,084 |
| Transcriber | 937 chronicle entries per run on average, 210 of them critical |
| Homeostasis H | 0.97 at steady state |
| Sponge | Levy inflow 10,357 with 0 spill; load inflow 708 with 626 spilled; heat inflow 151 with 0 spill |
| Variant Levy totals | 1,482 with flat weights, 16,786 with doubled colonize weight, 0 with no foragers, 5,917 with no pop-ups |

## Space and time

![Ramsey house floor plan coordinates with person and object traces](../ecosystem/figs/ramsey_floors.svg)

![3D steady-state positions of the Ramsey tank colored by cluster](../ecosystem/figs/ramsey_3d.svg)

Room coordinates are schematic, read from the public annotated plans at paulawoodward.net/maps-gallery and registered by landmarks across floors; the plans are axonometric and have no scale bar, so 0.04 m per plan pixel is an estimate and floor height is set at 3 m. Walking distance from JonBenét's room to the cellar by the walking graph is about 61 m. The coordinates carry a registration error of a few metres and rooms drawn dashed or hollow are inferred positions. Traces join waypoints that each cite their evidence nodes; unobserved gaps stay gaps.

| Track A | Track B | Distance | Time relation | Tank co-membership | Reading |
|---|---|---|---|---|---|
| Garrote (cord and brush handle on the neck, found about 13:00) | Garland strand tangled in the hair, same cellar spot | 0 m | same 10-minute stamp | 0.00 | Same place and time, no typed link, and the tank keeps them apart: the garland is pulled toward the staircase and note patch (C3), the garrote toward the cellar patch (C2). |
| Garland strand in the hair (cellar) | Cellar door latch and palm print, 2.8 m away | 2.8 m | 13:00 stamp vs window | 0.00 | Same reading as the row above. |
| JonBenét, John and the friend at the cellar room | Garrote, blanket and gown, garland, cellar door | 0 m | about 13:00, stated | 0.94 with the garrote | All located at one spot at the discovery. The tank binds the persons and the ligature items together; the garland is separated from the garrote (first row). |
| Patsy at the foot of the back spiral stair (note found about 05:45) | Garland on the spiral staircase, same spot | 0 m | 9 minutes apart; garland time is a window | 0.69 | The staircase garland and the note are at one location; the staircase garland and the garland in the hair are separate observables. |
| Patsy at the kitchen phone (911 at 05:52) | Pad and pen (pen replaced by the phone, 0 m); pads marked C (2.3 m); flashlight marked D (2.4 m) | 0 to 2.4 m | within 2 minutes; objects are windows | 0.99; 0.89; 0.81 | Everything the kitchen counter group holds sits within 2.5 m of the 911 call. Object times are observation windows, so this is spatial, not a timing claim. |
| Officer French at the rear door (no forced entry; note seen west of the kitchen) | Pads marked C (0.9 m); garland on the spiral stair (2.1 m) | 0.9 to 2.1 m | window vs window | 0.88; 0.71 | Window-level only. |
| Officer French and the friend at the cellar door (latch checks) | Paint tote with the bristle end (1.8 m) | 1.8 m | window vs window | 0.92 | The latched door and the tote that later held the bristle end are 1.8 m apart; the tote time is an observation window. |
| John, kitchen location (door and window checks, no times) | Flashlight (2.35 m); pineapple bowl (1.56 m) | 1.6 to 2.4 m | window vs window | 0.79; 0.80 | Weak: the kitchen centroid stands in for a statement with no stated place. |

Overlap rule: different tracks, within 3 m (floor counted at 3x) and within 10 minutes. 50 overlaps were found, 26 with no typed link, no shared record and no shared sequential cluster, and 20 tight (precision of an hour or better). Halving or doubling distance and time gives 27 to 86. Several wide windows overlap trivially, so the strongest readings are the stated-time rows. None of this says what anyone did; it says which recorded items sit in the same place at the same time.

| Observable | Cluster | Anchor x, y (m) | Final x, y (m) | Displacement (m) |
|---|---|---|---|---|
| O.pad | C3 | 19.12, -8.20 | 19.13, -8.23 | 0.03 |
| O.brush | C2 | 33.20, -20.96 | 33.06, -21.00 | 0.15 |
| F.cod | C2 | 34.40, -24.16 | 34.19, -24.06 | 0.23 |
| F.codis | C4 | 34.40, -24.16 | 33.99, -24.05 | 0.43 |
| P.pry | C3 | 18.48, -7.60 | 18.36, -8.07 | 0.49 |
| T.911 | C3 | 19.60, -10.48 | 19.14, -10.38 | 0.51 |
| L.long | C1 | 17.48, -5.80 | 17.88, -6.46 | 0.77 |
| P.win | C5 | 18.20, -14.48 | 18.57, -14.02 | 1.07 |
| O.gown | C2 | 34.40, -24.16 | 33.56, -23.23 | 1.26 |
| T.j10 | C5 | 18.20, -14.48 | 19.43, -14.84 | 1.32 |
| T.note | C3 | 17.48, -5.80 | 18.31, -7.88 | 2.24 |
| T.found | C2 | 34.40, -24.16 | 32.42, -22.21 | 2.84 |
| S.deny (placeless) | C4 | none | 28.48, -19.43 | 1.10 |
| J.lacy (placeless) | C4 | none | 31.97, -22.22 | 0.50 |
| J.gj (placeless) | C4 | none | 29.14, -19.49 | 1.93 |

Anchored nodes sit close to their rooms (median displacement 0.31 m); for placeless nodes the last column is the spread of the final position across runs (median 0.73 m). Anchors are springs, so typed ties can pull a node by a few metres: the timeline nodes T.last, T.found and T.open move about 3 m toward their typed neighbors.

## MIDI evaluation

![MIDI encoding of the Ramsey observables: pitch against onset, colored by velocity](../ecosystem/figs/midi_ramsey.svg)

> **Representational transform.** Rule: velocity = min(127, round(127 x salience / 90th-percentile salience)); pitch = 36 + 12 x (floor level + 1) + the x bin of 12; onset = rank of event-time start; a chord is a 30-minute bin. The capture rule (value above 75) and the 0.45 fountain scale come from the oroboro-os docs and the Paradox Engine code; the repo gives note-to-temperature only by rank. It does not discriminate here: 84 of 118 items are captured, and a first try with max-normalized velocity put one outlier at the top and compressed the rest. Capture and commit overlap only on P.pry.

| Time bin | Notes | Period | Velocity sum | Items |
|---|---|---|---|---|
| 59 | 52 | 26 Dec 05:30 to 06:00 | 3,591 | N.01 to N.31, T.note, T.noteloc, T.911, L.text, L.long, L.amt, L.film, L.south, L.noprint, L.house, O.flash, O.bowl, O.bowlprint, O.palm, O.garland, T.kid, P.noforce, P.porch, S.burke, S.audio, S.read |
| 74 | 10 | 26 Dec 13:00 to 13:30 | 1,164 | T.handled, T.rigor, F.cod, F.skull, F.order, F.lig, F.genital, F.pine, F.stun, F.clothes |
| 44 | 10 | 25 Dec 22:00 to 22:30 | 974 | O.pad, O.pen, O.false, O.brush, T.last, P.layout, P.keys, S.clothes, S.pine, S.same |
| 73 | 6 | 26 Dec 12:30 to 13:00 | 714 | O.cord, O.tapecord, O.gown, O.blanket, O.shoe, T.found |
| 60 | 6 | 26 Dec 06:00 to 06:30 | 582 | T.french, T.white, T.burke, P.locked, P.latch, P.light |

Chords are time bins, so they group by moment, not meaning. The 05:30 to 06:00 chord is large partly by construction: all 31 note sentences are stamped at the time the note was found, because the time it was written is unknown. The 13:00 chord holds the injury and body-handling items, and the 22:00 chord holds the evening-before items. Total ATP is 3,540 and the largest fountain height is 57.15 m. The files are out/midi/ramsey_ecosystem.mid and peterson_ecosystem.mid. Nothing here is evidence.

## Binary condensation of the note

> **Rule.** The note text becomes an 8-bit UTF-8 bit string B. Condensation is DEFLATE level 9, rho_Z = compressed bits / |B|; the run-length code is rho_R (Elias-gamma lengths); LZn is the Lempel-Ziv 1976 phrase count c times log2|B| over |B|; the case plane is the 0x20 bit of each character. NCD between two texts is (Z(xy) minus the smaller Z) over the larger Z. These measure surface repetition and form, not meaning, authorship or intent.

| Measure | Note | Reference windows and null |
|---|---|---|
| Characters / bits | 2,041 / 16,328 |  |
| Fraction of one bits | 0.454 | prose windows 0.42 to 0.46 |
| rho_R (run-length code, Elias-gamma) | 1.154 | prose 1.15 to 1.17: run-length coding expands text, as for any prose |
| rho_Z (DEFLATE level 9) | 0.492 | Wikipedia prose 0.476 (sd 0.046; 0.38 to 0.53); court order 0.482 (sd 0.032; 0.42 to 0.53) |
| LZn (Lempel-Ziv 1976) | 0.537 | Wikipedia prose 0.508 (sd 0.057); court order 0.516 (sd 0.037) |
| Case-plane transition rate | 0.0422 | Wikipedia 0.102 (0.055 to 0.167); court order 0.073 (0.052 to 0.104) |
| Own character-shuffle null (n = 40; 300 for the rate) | rho_Z 0.630, LZn 0.758; rate 0.0422 | note is far below the null for rho_Z and LZn, as any ordered text is; the case rate equals the null (z = -0.06) |

![Sliding-window condensability and case-change rate across the ransom note](../ecosystem/figs/binary_note.svg)

The note condenses like ordinary prose: its rho_Z and LZn lie inside the range of twelve same-length windows of Wikipedia prose and of a court order. Its case-change rate is lower than every reference window, and equal to its own shuffled value, which means its capital letters are isolated (sentence starts and a few acronyms) with no clustering. The most condensable window is the sentence offering an earlier call about 'an earlier delivery' (rho_Z 0.717 over 120 characters, against 0.76 to 0.88 for the other windows), which repeats the words early, earlier and delivery. Repeated word triples, twice each: follow our instructions, so I advise, I advise you, of your daughter, will result in, she dies if, she dies you, you stand a. The closest sentence pairs by NCD are N.09 with N.19 (0.515), N.09 with N.14 (0.531) and N.22 with N.23 (0.541), the last being the 99% and 100% chance sentences. Short sentences compress poorly (overhead), so per-sentence rho_Z of 0.8 to 1.3 is a length effect.

What this does not show: nothing about who wrote the note, whether it was composed in one sitting, or how it relates to any other text. It does show that the note is not unusual in compressibility, has few capitals, and repeats a handful of phrases and the word early.

## Pop-up log

Every pop-up of every run is saved in out/popup_logs.json. Across the 16 default Ramsey runs: 52 synthetic observables, 94 charge flips, 84 linguistic snippets and 32 seed perturbations, 16.4 per run. 88% of synthetic observables ended attached to a real cluster, which is by construction because each is wired to one to three real nodes, so attachment is not evidence. Switching pop-ups off changes the partition by Rand 0.99, and the heavy setting by 0.99. The log for the primary seed 20261128 follows. SYN nodes and snippets are synthetic placeholders and are not case facts.

| Tick | Type | Detail |
|---|---|---|
| 14 | new observable | SYN.001 [colonize] 'nickel meadow anchor signal'; linked to L.text (support) |
| 20 | new observable | SYN.002 [detach] 'signal umber zephyr orchid'; linked to N.16 (same_lever), F.clothes and O.tapebuy (contradict) |
| 27 | linguistic snippet | 'fjord anchor willow threshold paper indigo russet': 392 bits, rho_Z 1.102; nearest N.17, NCD 0.544 |
| 32 | linguistic snippet | 'fjord cobalt nickel fjord window kelp tundra xenon': 400 bits, rho_Z 1.060; nearest N.14, NCD 0.567 |
| 34 | seed perturbation | RNG re-seeded (1887744416); no floater moved |
| 51 | new observable | SYN.003 [extract] 'zephyr violet delta gable'; linked to N.23 (contradict), P.pry (support), F.cod (same_lever) |
| 60 | seed perturbation | RNG re-seeded (1202874636); jolted J.lacy, J.wolf, SYN.001 |
| 89 | linguistic snippet | 'cobalt yarrow russet umber meadow delta': 312 bits, rho_Z 1.179; nearest N.28, NCD 0.596 |
| 102 | new observable | SYN.004 [extract] 'tundra fjord orchid indigo'; linked to N.29 (same_lever), N.04 (contradict) |
| 133 | charge flip | C.proc, charge inverted until tick 173 |
| 147 | seed perturbation | RNG re-seeded (20538714); jolted P.locked, C.proc |
| 154 | linguistic snippet | 'copper lattice kelp ribbon ribbon willow anchor river': 424 bits, rho_Z 1.000; nearest N.14, NCD 0.600 |
| 166 | linguistic snippet | 'indigo lantern russet paper sable fjord umber zephyr': 416 bits, rho_Z 1.115; nearest N.17, NCD 0.569 |
| 174 | charge flip | F.bode, charge inverted until tick 214 |
| 178 | seed perturbation | RNG re-seeded (277906497); jolted S.same, J.wolf, C.file |
| 187 | charge flip | F.lig, charge inverted until tick 227 |
| 221 | linguistic snippet | 'sable ribbon indigo copper russet': 264 bits, rho_Z 1.242; nearest N.14, NCD 0.600 |
| 222 | linguistic snippet | 'cobalt gable ember ledger threshold copper juniper delta': 448 bits, rho_Z 1.018; nearest N.14, NCD 0.583 |
| 241 | seed perturbation | RNG re-seeded (1717687911); jolted L.know, S.pine, S.deny, SYN.001, SYN.004 |
| 252 | seed perturbation | RNG re-seeded (25969728); jolted P.keys, S.int, C.proc, SYN.002 |
| 264 | new observable | SYN.005 [exit] 'harbor russet meadow russet'; linked to T.j10 (support) |
| 282 | new observable | SYN.006 [fail] 'lantern amber lantern paper'; linked to N.13 (support), S.audio (contradict) |

## What sticks, drifts and locks

- Sticks: five patches persist across all 16 seeds, and the window group of five never changes.
- Sticks: 16 items never join a patch, including the whole-note node, the kidnap framing, the early-statement items and the entry-control keys.
- Drifts: timeline items T.last, T.found, T.open, T.note and P.well move 2 to 3 m from their rooms under typed ties; kitchen and cellar objects stay within 0.3 m. Placeless legal items J.gj, J.wolf and J.later move up to 1.9 m between seeds.
- Locks: 10 contradictions lock in the mesh in every run, 3 toggle with the seed, 7 stay frustrated in most runs. A lock is a consistent opposition, not a resolution.
- Space and time did the most work here: removing the proximity channel breaks three of five patches, while removing the foragers or the linguistic channel breaks none.

## Difference from the sequential pass

- Clusters: 10 sequential (9 of size 3 or more plus 1 singleton) against 5 patches plus 16 unclustered items. Agreement Rand 0.81 over the 87 common observables; 29 observables changed group.
- Commit: the sequential pass committed O.brush, F.cod, F.codis, F.lacy, J.gj and J.lacy. In the tank only P.pry commits in most runs, because the score depends on live lock, proximity and foraging, not a single pass.
- Recycle: 8 sequential, 10 in every run here, plus two in about 80% of runs.
- The note: one sequential cluster held the note observables with the paper, pen and false start (13 members); the tank puts all 31 sentences and the length, amount, film, dialect and no-print details in one patch, sends the whole-note node out, and moves the pad, pen and false start to the kitchen patch with the 911 timeline.
- The cellar checks join the discovery sequence, the body items and the injuries in one patch (C2), while the window group (C5) stands alone; the sequential pass held the cellar checks with the window and the 10:00 search.
- Shared tank with the Peterson record (8 runs, purely structural): 0 cross-case co-membership pairs and no mixed cluster; Ramsey keeps Rand 0.95 against its solo runs. Gates shift (Ramsey commit 4.5%, recycle 10.8%) through shared foragers and homeostasis only. The two cases have no linking edges, so no cross-case structure appears, as expected.

Observables that changed group relative to the sequential pass: 

O.tapebuy, O.flash, O.bowl, O.bowlprint, O.shoe, O.palm, O.garland, T.last, T.911, T.j10, F.nail, L.text, L.long, L.amt, L.film, L.south, L.noprint, L.cbi, P.win, P.well, P.winold, P.web, P.latch, P.layout, P.keys, S.clothes, S.read, S.same, J.later

.

## Limits and sources not accessed

- Public data only; the inputs are the 87 observables from the sequential pass, the sandbox and pip addenda, and 31 note sentences. The pip is not used in the tank; its role is played by the recycle gate.
- Floor coordinates are schematic with an estimated scale and a registration error of a few metres. Overlaps rest on those, on stated times, and on windows where no time is stated.
- Ramsey 911 transcript and interview verbatims were not retrieved and are not analyzed. The binary analysis covers the note text only.
- The note sentences carry the time the note was found, not when it was written, which is unknown.
- Typed edges and the event-time and place assignments are my construction; the configuration sweep shows which results depend on them.
- Pop-up attachment is by construction. The MIDI capture rule is non-discriminating. Binary measures surface form only. Oasis and Levy route and book items; neither tests truth.
- No class, person or account is favored here. This is a model of a real child's death and makes no claim to solve the case.


See [SEQUENTIAL_APPENDIX.md](SEQUENTIAL_APPENDIX.md) for the earlier sequential, sandbox and pip passes, and [SOURCES.md](SOURCES.md) for the source register.
