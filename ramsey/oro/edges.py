from nodes import N
E = []
def e(a, b, t, note=""): E.append(dict(a=a, b=b, type=t, note=note))
ids = {n["id"] for n in N}
# ---- supersede (old -> new): later record corrects/replaces the earlier framing ----
e("T.kid","F.cod","supersede","kidnapping frame replaced by homicide reclassification once the body was found (French conclusion; autopsy)")
e("F.uw","F.codis","supersede","1997 mixture-only exclusion statement superseded as the working profile by the 2003 developed 10-marker profile from the same stain")
# ---- contradict (not a supersession): unresolved unless a clear node supports both ends ----
e("S.pine","F.pine","contradict","parents' account of immediate bedtime without recalled feeding vs fruit material in the digestive tract and a bowl on the table")
e("S.clothes","F.clothes","contradict","last-seen clothing stated as red turtleneck vs white top on the body")
e("S.burke","S.audio","contradict","Burke asleep until woken vs enhanced-audio claim (claim is outside the released record)")
e("P.locked","P.win","contradict","John: all windows locked that morning vs the same John's 10:00 sighting of a broken, partly open window")
e("P.noforce","P.pry","contradict","no obvious forced entry at first check vs later-noted apparent pry mark at the kitchen door jamb")
e("P.noforce","P.well","contradict","no forced entry at first check vs window-well disturbance and entry experiments")
e("P.well","P.winold","contradict","signs read as recent disturbance vs John's account of an earlier break (neither dated)")
e("O.tapecord","O.brush","contradict","same ligature assembly: one component traced to the house, others not traced to it")
e("L.six","L.cbi","contradict","six examiners 'probably did not' vs CBI 'indications' that Patsy wrote it")
e("F.bode","F.lacy","contradict","lab: mixtures, not single-source, one side not resolved for two family members vs DA: profile 'matched' and 'belongs to the perpetrator'")
e("F.lacy","F.multi","contradict","DA's single-profile match vs expert review of at least two further contributors")
e("J.lacy","J.later","contradict","2008 'not suspects' vs later officials: exoneration on one item 'absurd'; letter not legally binding")
e("J.wolf","J.gj","contradict","civil ruling leaning to intruder evidence vs grand-jury true bills on the parents (different standards)")
e("F.stun","F.cod","contradict","a stun-gun reading vs a coroner report that names no instrument (interpretation, not a lab conflict)")
e("T.noteloc","T.note","contradict","note on the floor west of the kitchen vs on the bottom step")
e("T.white","T.911","contradict","friend's arrival about 06:00 (court) vs 07:13 (CrimeTimelines)")
e("P.light","P.noforce","contradict","no snow on walkways (court) vs light snow on the ground (Arndt) bears on a footprint check")
e("S.read","T.note","contradict","Patsy read the whole note vs only the first lines (Arndt vs court record)")
# ---- agree edges (support / mirror): same fact seen in different records, or one fact supporting another ----
sup = [
("O.pad","O.pen"),("O.pad","O.false"),("O.pen","O.false"),("O.pad","L.long"),("L.long","L.noprint"),("L.text","L.long"),("L.text","L.south"),("L.text","L.amt"),
("L.text","L.film"),("L.text","L.house"),("L.six","L.south"),("L.know","L.house"),("L.know","P.layout"),("L.know","P.keys"),
("O.brush","O.cord"),("O.cord","F.lig"),("F.lig","F.cod"),("F.skull","F.cod"),("F.genital","F.cod"),("F.order","F.cod"),("F.order","F.skull"),("F.stun","F.skull"),
("O.tapecord","O.items"),("O.bed","O.items"),("O.bed","O.cord"),("O.gown","O.blanket"),("O.shoe","O.palm"),("O.shoe","P.well"),("O.palm","P.latch"),
("F.uw","F.nail"),("F.codis","F.uw"),("F.bode","F.codis"),("F.lacy","F.codis"),("F.multi","F.bode"),("F.retest","F.multi"),("F.retest","F.codis"),("F.lacy","J.lacy"),
("T.last","T.note"),("T.note","T.911"),("T.911","T.open"),("T.open","T.found"),("T.found","T.handled"),("T.found","T.rigor"),("T.rigor","F.order"),
("T.french","P.latch"),("T.white","P.latch"),("T.white","P.light"),("T.j10","P.win"),("T.found","P.latch"),("T.nocall","L.text"),("T.burke","S.burke"),
("T.scream","P.layout"),("T.scream","P.heard"),("P.heard","P.layout"),("P.noforce","P.locked"),("P.noforce","P.porch"),("P.noforce","P.keys"),("P.win","P.winold"),
("P.win","P.web"),("P.win","P.well"),("P.pry","P.locked"),("P.latch","P.layout"),("O.bowl","F.pine"),("O.bowl","O.bowlprint"),("O.bowl","S.pine"),
("S.clothes","T.last"),("S.same","T.open"),("S.int","S.deny"),("S.int","S.same"),("S.deny","J.lacy"),("S.read","L.house"),("O.garland","T.found"),("O.garland","O.gown"),
("J.gj","S.deny"),("J.gj","C.std"),("J.wolf","C.std"),("J.lacy","C.std"),("J.open","F.retest"),("J.open","C.file"),("C.file","F.retest"),("C.proc","T.open"),("C.proc","T.handled"),
("C.people","T.last"),("O.flash","F.skull"),("O.flash","O.bowl"),("T.kid","T.911"),("T.kid","T.nocall"),("S.audio","S.burke"),("F.clothes","O.gown"),("F.genital","O.brush"),
]
for a,b in sup:
    assert a in ids and b in ids,(a,b)
    e(a,b,"support")
# clear node supports BOTH ends of the legal contradiction -> resolved by the repo rule (a clear node supporting both endpoints)
