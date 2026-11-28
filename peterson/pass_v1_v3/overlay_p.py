"""Overlay stage (t111u). SPECULATIVE STRUCTURAL MAPPING ONLY. No verdict.
Overlay nodes are derived map features (G.*) and dated windows (TL.*). They carry no claim of their own: they are structural anchors
that tie existing claim nodes together by shared place or shared time window. Edges are neutral (non-polar) 'colocated_space' / 'colocated_time'.
Overlay nodes inherit the EARLIEST origin date of their members (no novelty is created by drawing a map)."""
import nodes_p as n
TIGER="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html"
OSM="https://www.openstreetmap.org/copyright"
LATIMES="https://www.latimes.com/archives/la-xpm-2005-mar-17-me-peterson17-story.html"
# place -> (label, members, on_bay_map?, location basis)
G = {
 "G.berkeley_marina": ("Berkeley Marina (launch point; Dec 24 parking receipt, 12:54 pm)", ["T.marina_trips","T.dog_marina","T.dog_defense","T.fishing_story","V.boat_towed","V.jan_vehicles","T.boat_search"], True, "named in opinion; OSM node"),
 "G.brooks_area":     ("Brooks Island area (Peterson's reported fishing area; Cheng's southern-tip estimate)", ["T.fishing_story","T.boat_search","T.cheng","T.bodies"], True, "named in opinion; ring is schematic"),
 "G.laci_recovery":   ("Point Isabel (Laci's remains, Apr 14, 2003)", ["T.bodies","T.clothing","T.cheng","P.feagin","P.feagin15"], True, "named in opinion; OSM centroid"),
 "G.conner_recovery": ("East shore ~1 mile from Brooks Island's southern tip (Conner, Apr 13, 2003); precise point not given", ["T.bodies","T.cheng","P.feagin","T.devore"], True, "opinion: 'about a mile from' the tip; direction only"),
 "G.cheng_path":      ("Cheng schematic path: anchor point between Brooks Island and the marina, migrating to the recovery sites", ["T.cheng","P.cheng_decl","T.bodies"], True, "schematic, from description in Exh. 3 / Order"),
 "G.feagin_origin":   ("Feagin: most probable origin south of Point Isabel / Albany Bulb; counter-clockwise flow", ["P.feagin","P.feagin15","D.order_feagin"], True, "schematic, from description in Exh. 3"),
 "G.warehouse":       ("Peterson's leased warehouse, Modesto (about 90 miles from the marina) -- OFF the Bay map", ["V.boat_storage","T.anchor","T.cement_workbench","T.cement_trailer","V.trailer_rings","V.concrete_defense","TA.theory","T.hair","V.trailer_boat"], False, "'Modesto' (opinion); no street address used"),
 "G.home":            ("Peterson residence, Modesto -- OFF the Bay map", ["TA.moved","TA.cover_gas","T.no_forced","T.burglary_def","T.clothing"], False, "'Modesto' (opinion); no street address used"),
}
# dated windows. kind 'event' = date of the event described; 'record' = date the item entered the record (filing / ruling / testimony)
TL = {
 "TL.w1_nov19_dec9":  ("Nov 19 - Dec 9, 2002", "event", ["F.nov19_records","T.first_holiday","T.boat_search","T.boat_buy","V.boat_purchase","V.boat_anchor_origin"]),
 "TL.w2_dec20_24":    ("Dec 20 - 25, 2002", "event", ["V.boat_storage","T.anchor","TA.truck_dec24","TA.two_items","V.truck","F.maine_calls","T.frey_lies","T.fishing_story","T.devore","T.defense_ga","P.devore_1984"]),
 "TL.w3_dec26_31":    ("Dec 26 - 31, 2002", "event", ["TA.moved","TA.cover_gas","TA.cover_tests","T.dog_marina","T.dog_defense","F.police_contact","F.nye_paris"]),
 "TL.w4_jan2003":     ("Jan 2003", "event", ["T.marina_trips","V.jan_vehicles","F.jan6_admission","F.wiretap","T.post_actions"]),
 "TL.w5_apr2003":     ("Apr 2003", "event", ["T.bodies","V.mercedes","T.april_explain"]),
 "TL.w6_trial2004":   ("Mar 2004 - Dec 2004 (trial)", "record", ["T.cheng","T.devore","T.dog_limits","T.boat_stability","T.boat_video","T.finances","T.finances_def","F.recorder","F.motive_closing","V.truck_sold","T.verdict","T.cement","T.hair"]),
 "TL.w7_2015_2020":   ("Nov 2015 - Oct 2020 (first petition, opinion)", "record", ["P.hab2015","P.hab2015_ruling","P.jeanty","P.feagin15","P.cheng_decl","P.burglary"]),
 "TL.w8_2025_2026":   ("Aug 2025 - Apr 2026 (third petition, Order)", "record", ["P.hab2025","P.doubilet","P.doubilet_same","P.devore_leaf","P.feagin","P.claim12","P.laci_boat","D.order_all","D.order_doubilet","D.order_feagin","D.order_claim12","D.order_frey","D.order_actual","F.recorded_admission","T.cement_trailer","T.cement_workbench","TA.cover_boat_use","D.laip","D.da"]),
}
byid = {x["id"]: x for x in n.N}
def _mk(i, label, members, extra_src, dom):
    m = [byid[k] for k in members]
    return dict(id=i, domain=dom, role="context", text=label, quote=None, qfile=None, src=sorted({s for x in m for s in x["src"]} | set(extra_src)), origin=min(x["origin"] for x in m), note="overlay anchor; members=" + ",".join(members))
N = [_mk(i, v[0], v[1], [TIGER, OSM] if v[2] else [], "overlay_space") for i, v in G.items()] + [_mk(i, v[0], v[2], [], "overlay_time") for i, v in TL.items()]
E = []
for i, v in G.items():
    for k in v[1]: E.append(dict(a=i, b=k, type="colocated_space", note="structural: node's described place coincides with this map feature (" + v[3] + ")"))
for i, v in TL.items():
    for k in v[2]: E.append(dict(a=i, b=k, type="colocated_time", note=f"structural: node's {v[1]} date falls in this window"))
E.append(dict(a="G.cheng_path", b="G.feagin_origin", type="colocated_space", note="structural: both schematic overlays describe the same embayment; their relation stays the polar edge T.cheng-P.feagin (contradict)"))
E.append(dict(a="G.brooks_area", b="G.cheng_path", type="colocated_space", note="structural: Cheng's estimate is around Brooks Island"))
E.append(dict(a="G.warehouse", b="TL.w2_dec20_24", type="colocated_time", note="structural: Dec 20 and Dec 24 warehouse events"))
E.append(dict(a="G.berkeley_marina", b="TL.w2_dec20_24", type="colocated_time", note="structural: Dec 24 marina parking receipt"))
E.append(dict(a="G.berkeley_marina", b="TL.w3_dec26_31", type="colocated_time", note="structural: Dec 28 dog work at the marina"))
E.append(dict(a="G.berkeley_marina", b="TL.w4_jan2003", type="colocated_time", note="structural: January marina trips"))
E.append(dict(a="G.laci_recovery", b="TL.w5_apr2003", type="colocated_time", note="structural: Apr 13-14 recoveries"))
E.append(dict(a="G.conner_recovery", b="TL.w5_apr2003", type="colocated_time", note="structural: Apr 13-14 recoveries"))
ids = {x["id"] for x in n.N} | {x["id"] for x in N}
for e in E: assert e["a"] in ids and e["b"] in ids, e

# ---- dated events for the timeline overlay (all dates from sources already in the node set; None = not retrieved) ----
EV = [  # (start, end, label, category, node ids, source label)
 ("2002-11-19","2002-11-19","Frey calls Peterson (3 calls); they meet Nov 20","frey",["F.nov19_records"],"advocacy-hosted exhibit copy"),
 ("2002-12-07","2002-12-08","Computer searches: boats, ramps, charts, currents","boat",["T.boat_search"],"Cal. Sup. Ct. 2020"),
 ("2002-12-09","2002-12-09","Boat purchased ($1,400 cash per seller via CNN); Frey told 'lost' wife","boat",["T.boat_buy","V.boat_purchase","T.first_holiday"],"opinion; CNN"),
 ("2002-12-20","2002-12-20","Laci visits warehouse; fishing items bought","boat",["V.boat_storage"],"Order; opinion"),
 ("2002-12-23","2002-12-25","Dec 23 PO box; 'Maine' calls to Frey (Dec 23, 25)","frey",["F.maine_calls","T.frey_lies"],"opinion"),
 ("2002-12-24","2002-12-24","Laci reported missing; marina parking receipt 12:54 pm; truck: umbrellas + tarp; boat/anchor at warehouse","tarp",["TA.truck_dec24","T.anchor","V.boat_storage"],"opinion; Modesto Bee"),
 ("2002-12-27","2002-12-27","Search warrants: boat cover (gas odor, wet stain; concrete chunks) and blue tarp in sheds; umbrellas in yard","tarp",["TA.moved","TA.cover_gas","T.cement"],"opinion; Order; Modesto Bee"),
 ("2002-12-28","2002-12-28","Dogs at the Berkeley Marina (one alerts; one finds no trail)","trial",["T.dog_marina","T.dog_defense"],"opinion"),
 ("2002-12-30","2002-12-30","Frey contacts police; agrees to tape calls","frey",["F.police_contact"],"opinion"),
 ("2002-12-31","2002-12-31","Recorded call: 'Eiffel Tower'","frey",["F.nye_paris"],"opinion; CNN"),
 ("2003-01-05","2003-01-27","Five Jan marina trips in different vehicles (Jan 5, 6, 9, 26, 27)","vehicle",["T.marina_trips","V.jan_vehicles"],"opinion"),
 ("2003-01-06","2003-01-06","Recorded call: Peterson tells Frey he was in Modesto","frey",["F.jan6_admission"],"CBS"),
 ("2003-01-13","2003-01-29","Lease notice (Jan 13); Laci's car traded (Jan 29)","vehicle",["T.post_actions"],"opinion"),
 ("2003-04-12","2003-04-12","Car bought in mother's name, $3,600 cash","vehicle",["V.mercedes"],"opinion"),
 ("2003-04-13","2003-04-14","Conner (Apr 13) and Laci (Apr 14) recovered","recovery",["T.bodies"],"opinion"),
 ("2003-04-18","2003-04-18","Arrest","trial",["V.mercedes"],"opinion; advocacy-hosted Court TV list"),
 ("2004-03-01","2004-03-01","Jury selection begins","trial",["T.verdict"],"opinion"),
 ("2004-03-01","2004-11-12","Trial period: Cheng, DeVore, dog handlers, Frey, boat seller testify (individual testimony dates not retrieved for all)","trial",["T.cheng","T.devore","T.dog_limits"],"opinion"),
 ("2004-07-07","2004-07-07","Seller of the boat testifies","boat",["V.boat_purchase"],"advocacy-hosted transcript"),
 ("2004-08-10","2004-08-16","Frey testifies; recordings played","frey",["F.frey_cell_only","F.recorder","F.nye_paris","F.jan6_admission"],"CBS; CNN"),
 ("2004-11-12","2004-11-12","Guilt verdict","trial",["T.verdict"],"LA Times; advocacy-hosted sentencing transcript"),
 ("2004-12-13","2004-12-13","Penalty verdict; sentence Mar 16, 2005","trial",["T.verdict"],"LA Times"),
 ("2015-11-23","2015-11-23","First habeas petition (fetal age; Cheng/hydrology)","filing",["P.hab2015","P.jeanty","P.feagin15"],"Order"),
 ("2020-08-24","2020-08-24","Cal. Sup. Ct. opinion: guilt affirmed, death sentence reversed","ruling",["T.verdict"],"Justia/Cal. Sup. Ct."),
 ("2020-10-14","2020-10-14","First petition ruled on","ruling",["P.hab2015_ruling"],"Order"),
 ("2025-08-04","2025-08-04","Third petition (Doubilet, Feagin, Claim 12)","filing",["P.hab2025","P.doubilet","P.feagin","P.claim12"],"Order"),
 ("2026-04-27","2026-04-27","Judge Hill's Order denies the petition","ruling",["D.order_all","D.order_claim12","T.cement_workbench","T.cement_trailer"],"Order"),
]
# scientific-claim intervals for 'when Conner died' (dates as stated in sources; no new numbers)
SCI = [("DeVore (trial testimony): Dec 21-24, 2002 (avg Dec 23)","2002-12-21","2002-12-24","T.devore","opinion"),
       ("Doubilet (2025 declaration): Dec 28, 2002 - Jan 5, 2003","2002-12-28","2003-01-05","P.doubilet","Order; Exh. 1"),
       ("Jeanty (2015 declaration): Jan 3, 2003 with the 'correct' formula","2003-01-03","2003-01-03","P.jeanty","Order"),
       ("Defense trial expert: 'after Christmas'","2002-12-25","2003-01-05","T.defense_ga","opinion (no end date given; bar is open-ended, drawn to the Jan 5 limit of the axis only for display)")]
