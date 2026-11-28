# Observable register for the Oroboro pass over the public JonBenet Ramsey record.
# Every node is an observable DECLARED IN ADVANCE (before any scoring). Fields:
#  id, dom (reporting tag only; the pipeline does not use it for clustering except tie-break glue),
#  kind (Levy kind: colonize=settled/consistently recorded, detach=modification/qualification,
#        fail=claim not supported by the record, exit=superseded, extract=open item, clear=context),
#  text, src=list of source-register ids, tier override optional, lev=lever tags for same_lever edges.
SRC = {
 # id: (label, tier_weight, date_float or None, tier_name, url)
 "FR": ("Officer French field report, 26 Dec 1996 (circulated scan; I OCR'd it)", 7, 1996.99, "B circulated copy of primary", "https://www.jonbenetramsey.com/wp-content/uploads/2025/02/1996-12-26-frenchreport.pdf"),
 "AR": ("Det. Arndt supplemental report, 8 Jan 1997 (circulated scan; OCR'd; filed 13 days after events, researchers flag errors)", 7, 1997.02, "B circulated copy of primary", "https://www.jonbenetramsey.com/wp-content/uploads/2025/02/1997-01-08-Suplemental-Report-LindaArndt.pdf"),
 "WA": ("Search-warrant affidavits: Boulder 26 Dec 1996 & 30 Jan 1997; Michigan 5 Jan 1997 (circulated scans; OCR'd/read)", 7, 1996.99, "B circulated copy of primary", "https://www.jonbenetramsey.com/casefiles/"),
 "CB": ("CBI DNA laboratory report, 15 Jan 1997 (circulated; text read)", 7, 1997.04, "B circulated copy of primary", "http://jonbenetramsey.pbworks.com/w/file/fetch/159597612/19970115-CBIrpt-2.pdf"),
 "BO": ("Bode Technology touch-DNA report, 24 Mar 2008 (circulated; read)", 7, 2008.23, "B circulated copy of primary", "https://shakedowntitle.com/wp-content/uploads/2016/05/ramsey-dna-report-03-24-08.pdf"),
 "WO": ("Wolf v. Ramsey, 253 F. Supp. 2d 1323 (N.D. Ga. 31 Mar 2003) (court record; civil summary judgment; facts are party-stipulated or viewed favorably to the non-movant)", 14, 2003.25, "A court record", "https://law.justia.com/cases/federal/district-courts/FSupp2/253/1323/2567726/"),
 "GJ": ("Grand-jury true-bill pages (4 signed pages of an 18-page indictment), voted Oct 1999, released 25 Oct 2013", 14, 2013.82, "A court record", "https://coldcasecameron.com/wp-content/uploads/2014/02/ramsey-grand-jury-indictments.pdf"),
 "LA": ("DA Mary Lacy letter to John Ramsey, 9 Jul 2008 (agency release; read via Bustle transcript, cross-checked CNN/ABC)", 14, 2008.52, "A agency release", "https://www.bustle.com/articles/182364-the-transcript-of-the-boulder-district-attorneys-apology-to-the-ramsey-family-cites-important-dna-evidence"),
 "BP": ("City of Boulder / Boulder PD case page incl. 2025 and 2026 updates (agency release)", 14, 2026.9, "A agency release", "https://bouldercolorado.gov/jonbenet-ramsey-homicide"),
 "DP": ("Denver Post, 'Evidence voluminous but tricky', 14 Oct 1999 (news summary of warrants, autopsy; some unnamed sources)", 4, 1999.79, "C secondary summary", "https://extras.denverpost.com/news/ram1014k.htm"),
 "WI": ("Wikipedia, 'Killing of JonBenet Ramsey' (encyclopedic summary, read 28 Nov 2026)", 4, None, "C secondary summary", "https://en.wikipedia.org/wiki/Murder_of_JonBen%C3%A9t_Ramsey"),
 "CT": ("CrimeTimelines JonBenet Ramsey page (compilation citing records)", 4, None, "C secondary summary", "https://crimetimelines.com/jonbenet-ramsey-homicide"),
 "CJ": ("Clutch Justice Record Index and house map (finding aid, Nov 2026)", 4, 2026.86, "C secondary summary", "https://clutchjustice.com/jonbenet-ramsey-record-index/"),
 "CS": ("9News/Daily Camera 2016 review of 2008 DNA records; Colorado Sun 11 Nov 2026; Fox/ABC Nov 2026 briefing coverage", 4, 2016.7, "C secondary summary", "https://coloradosun.com/2026/11/11/dna-could-solve-jonbenet-ramsey-investigation/"),
 "RJ": ("Remembering JonBenet explainer text (advocacy site commentary; PDFs themselves are records)", 2, None, "D commentary / unauthenticated", "https://www.jonbenetramsey.com/casefiles/"),
}
N = []
def n(id, dom, kind, text, src, lev=(), tier=None, date=None):
    N.append(dict(id=id, dom=dom, kind=kind, text=text, src=list(src), lev=list(lev), tier=tier, date=date))

# ---------------- Objects and scene provenance (O) ----------------
n("O.pad","Object","colonize","Ransom-note paper came from the middle of a notepad kept in the house; further sheets missing, not located",["WO","DP","CT"],["house-source","staging-signal"])
n("O.pen","Object","colonize","Felt-tip/Sharpie-type pen used for the note was a house pen, found replaced in its usual place by the phone",["WO","DP"],["house-source","staging-signal"])
n("O.false","Object","colonize","Another page in the same pad bore 'Mr. and Mrs. I', widely read as an abandoned first start of the note",["WO","CT"],["house-source","staging-signal"])
n("O.brush","Object","colonize","Garrote handle was the middle of a broken paintbrush; bristle end found in the paint tote in the basement; the lower third never found",["WO","DP","WI"],["house-source","ligature"])
n("O.cord","Object","colonize","White nylon cord on neck (17 in. free end wound around the brush handle) and a similar cord on the right wrist",["DP","WO","AR"],["ligature"])
n("O.tapecord","Object","extract","Black duct tape on the mouth (both ends torn, from a used roll) and the cord were not sourced to the house; fibres and animal hairs on tape/hands unsourced",["WO"],["ligature","outside-source"])
n("O.tapebuy","Object","extract","Anecdote of a store clerk helping Patsy find duct tape in Dec 1996; receipts show no such purchase (book-sourced via news)",["DP"],["ligature","outside-source"],tier=2)
n("O.flash","Object","extract","A flashlight on the kitchen counter, said by unnamed sources to be wiped of prints and a possible skull-injury instrument",["DP"],["staging-signal","house-source"],tier=2)
n("O.bowl","Object","colonize","A bowl of pineapple with a spoon was on the kitchen table in scene photographs",["DP","WI"],["kitchen-food"])
n("O.bowlprint","Object","extract","Patsy's fingerprints on the pineapple bowl, per police reports cited by secondary sources (no public print report)",["WI"],["kitchen-food"],tier=2)
n("O.gown","Object","colonize","Pink Barbie nightgown found in the wine cellar by the body; JonBenet's blood found only on her body and that gown",["WO","DP"],["scene-body"])
n("O.blanket","Object","colonize","White blanket over the body; an unidentified Caucasian pubic/axillary hair on it matched no Ramsey",["WO","DP"],["scene-body","outside-trace"])
n("O.shoe","Object","extract","HI-TEC shoeprints in basement mould (one partial near the body) matched no household shoes; undated, could predate the event",["WO","DP"],["outside-trace","basement"])
n("O.palm","Object","extract","Palm print on the wine-cellar door matched no family member or friend printed",["WO","DP"],["outside-trace","basement"])
n("O.items","Object","extract","Per the civil record: an unowned baseball bat outside with fibres like the basement carpet, rope in a brown paper sack in the guest room, brown cotton fibres on body/brush/tape/cord matching nothing in the house",["WO"],["outside-trace","ligature"])
n("O.bed","Object","extract","Fibres consistent with the garrote cord were reported on JonBenet's bed; brown-sack fragments in her bed vacuuming and in the body bag (civil record)",["WO"],["outside-trace","ligature"])
n("O.garland","Object","colonize","Green Christmas garland tangled in her hair, like the garland on the spiral staircase; dark fibres on her top",["AR","CT","DP"],["scene-body","house-source"])

# ---------------- Timeline and sequence (T) ----------------
n("T.last","Timeline","colonize","Last seen alive in bed about 22:00-22:30 on 25 Dec; parents report returning from a party at about 22:00 and putting both children to bed",["FR","AR","WA","WO","CT"],["timeline","statement-account"])
n("T.kid","Timeline","exit","First response framed as a possible kidnapping; scene handled as such; reclassified as homicide on the afternoon body discovery",["FR","WA","WO"],["timeline","handling"])
n("T.note","Timeline","colonize","Patsy reports finding the note about 05:45 at the bottom of the back spiral staircase after finding JonBenet's room empty",["FR","AR","WA","WO","CT"],["timeline","note-site"])
n("T.noteloc","Timeline","detach","French writes the note lay on the wooden floor just west of the kitchen and he is uncertain who moved it, versus 'bottom step' elsewhere",["FR","AR","WA"],["timeline","note-site"])
n("T.911","Timeline","colonize","911 call at 05:52; officers French and Veitch at the house about 05:55; friends and clergy arrive between about 06:00 and 07:13 (sources differ); Arndt about 08:10",["FR","WA","CT","AR"],["timeline","handling"])
n("T.open","Timeline","colonize","Only JonBenet's bedroom was sealed (about 10:30); people moved freely through the house; visitors tidied the kitchen",["WO","WI","CT","CJ","WA"],["handling"])
n("T.french","Timeline","colonize","Early on, French tried the basement door to the far room, found it latched from above and did not open it (a kidnapper-exit check, not a body search)",["FR","AR","WI"],["basement","timeline"])
n("T.white","Timeline","detach","A friend searched the basement within about 15 minutes of arriving (about 06:15 in the court record; CrimeTimelines puts the friends' arrival at 07:13), found the cellar room dark, did not enter and re-secured the latch",["AR","WO"],["basement","timeline"])
n("T.j10","Timeline","colonize","About 10:00 John searched the basement alone, found the broken window partly open with a suitcase beneath it, and did not report finding her",["WO","CT"],["timeline","basement"])
n("T.found","Timeline","colonize","About 13:00 at Arndt's request John and a friend searched; John opened the cellar door and found her under a blanket, removed the tape, carried her upstairs",["AR","WA","WO","CT","WI"],["timeline","handling"])
n("T.handled","Timeline","colonize","Body moved, covered and handled before scene processing; cord and tape disturbed; scene secured only afterwards",["AR","WO","WI"],["handling"])
n("T.rigor","Timeline","colonize","At about 13:05 Arndt noted rigor, livor, cool skin, dried mucus and an odour of decay; coroner could not fix time of death (13:23 is the pronouncement time)",["AR","WA","DP","CT"],["timeline","forensic-time"])
n("T.nocall","Timeline","colonize","No call or ransom contact came between about 08:00 and 13:00; no one claimed the money",["AR","WA","WI"],["timeline","staging-signal"])
n("T.scream","Timeline","extract","A neighbour reported a child's scream after midnight; another saw the kitchen lit about midnight; experiments suggest the basement vent could carry sound outside but not to the third floor",["WO","WI"],["timeline","acoustics"])
n("T.burke","Timeline","colonize","Burke (9) was woken by his father after police arrived and taken to friends before Arndt arrived",["FR","AR"],["timeline","statement-account"])

# ---------------- Forensic and biological (F) ----------------
n("F.cod","Forensic","colonize","Cause of death: asphyxia by strangulation associated with craniocerebral trauma; manner homicide (autopsy 27 Dec 1996)",["WO","DP","WI","CT","BP"],["injury"])
n("F.skull","Forensic","colonize","8.5-inch linear fracture right skull, scalp and cerebral contusions, small subdural bleed read as perimortem; no visible head wound when found",["WO","DP","CT"],["injury"])
n("F.order","Forensic","extract","Coroner could not say whether skull fracture or strangulation was the fatal cause, nor the time of death",["DP"],["injury","forensic-time"])
n("F.lig","Forensic","colonize","Deep ligature furrow around the whole neck with hemorrhage/abrasion; autopsy reads as alive when strangled and struggling at the cord",["DP","WO","CT"],["injury","ligature"])
n("F.genital","Forensic","colonize","Vaginal mucosal abrasion and congestion; no semen found; area appeared wiped; both parties accept injury consistent with assault shortly before death (clinical statement only)",["DP","WO","CT","WI"],["injury"])
n("F.pine","Forensic","colonize","Autopsy found fruit material 'which may represent pineapple' in the digestive tract, eaten some hours before death",["DP","WI"],["kitchen-food","forensic-time"])
n("F.stun","Forensic","extract","Patterned marks on right face and lower left back; a defence-retained pathologist reads them as consistent with a stun gun; coroner's report does not name an instrument",["WO"],["injury","outside-trace"])
n("F.uw","Forensic","colonize","1997 CBI: blood in the underwear is a mixture, major component JonBenet; listed Ramsey family members and others excluded if the minor part is single-source",["CB","LA","CT"],["dna","outside-trace"])
n("F.nail","Forensic","colonize","1997 CBI: both fingernail samples are mixtures with JonBenet major; unidentified male material reported not matching any Ramsey",["CB","WO"],["dna","outside-trace"])
n("F.codis","Forensic","colonize","2003: a 10-marker male profile (UM1) developed from the underwear stain; searched in CODIS (about 1.6 million profiles), no match",["WI","CS","LA"],["dna","outside-trace"])
n("F.bode","Forensic","colonize","2008 Bode touch DNA, long-johns waistband: right exterior half is a victim-plus-male mixture excluding all five listed family members; left exterior half (partial) leaves Burke and Patricia neither included nor excluded; lab notes likely more than two contributors, not single-source",["BO"],["dna","outside-trace"])
n("F.lacy","Forensic","detach","2008 DA position: the unknown male profile in the underwear 'matched' DNA at both waist sides and 'belongs to the perpetrator'; follow-up CBI testing said autopsy handling was not the source",["LA","CT"],["dna","legal"])
n("F.multi","Forensic","extract","Later expert review for 9News/Camera: material from at least two people beyond the child; UM1 may be a composite, and a touch-DNA deposit has no timing or mechanism",["CS","WI"],["dna","outside-trace"])
n("F.retest","Forensic","extract","Nov 2026: Boulder PD/DA retesting items with newer methods since fall 2025; the stain is a mixed sample, not unlimited, may be consumed; no lab selected; results not public",["BP","CS"],["dna","open-data"])
n("F.clothes","Forensic","colonize","Found in a white long-sleeved knit top with a star, long underwear over 'Wednesday' underwear",["AR","DP","WA"],["scene-body","statement-account"])

# ---------------- Note: linguistic and knowledge (L) ----------------
n("L.text","Note","colonize","Note of about 2.5-3 pages addressed to Mr. Ramsey: 'small foreign faction', $118,000, two men guarding, no police on pain of beheading, 'S.B.T.C.', 'Victory!'",["WO","WI","DP","WA"],["note-text"])
n("L.long","Note","colonize","One of the longest ransom notes on record; an FBI view cited that writing so long a note at the scene is unusual",["WO","WI"],["note-text","staging-signal"])
n("L.amt","Note","extract","$118,000 is near John's prior-year bonus, which he pointed out; investigators weighed who could know it, and a Psalm 118 reading",["WI"],["note-text","knowledge"])
n("L.film","Note","extract","Phrasing is reminiscent of films (Dirty Harry, Speed, Ransom and others have been proposed)",["WI"],["note-text"],tier=2)
n("L.south","Note","colonize","'Use that good southern common sense' fits neither parent's origin (Michigan; West Virginia)",["WO"],["note-text","knowledge"])
n("L.noprint","Note","extract","Per secondary accounts the note carried no prints beyond Patsy's and officers'; police read it as staged; initialisms and exclamation points noted",["WI"],["note-text","staging-signal"])
n("L.six","Note","detach","Six document examiners (four police-hired): John eliminated; none identified Patsy; consensus 'probably did not' (4.0-4.5 on a 5-point elimination scale); writer not seen disguising hand",["WO"],["note-text","authorship"])
n("L.cbi","Note","extract","CBI examiner Ubowski: John eliminated, Burke probably not; Patsy not eliminated, 'indications' she wrote it, but exemplars incomplete",["DP","WA","CT","WI"],["note-text","authorship"])
n("L.know","Note","detach","Boulder PD affidavit: perpetrators would need personal knowledge of the 8,000 sq ft house, its stairways, the family schedule and the Michigan trip",["WA"],["knowledge","access"])
n("L.house","Note","colonize","Patsy first thought the note might have been left by the housekeeper; the note's content named a bank, a brown bag and a 08:00-10:00 call",["AR"],["knowledge","statement-account"])

# ---------------- Spatial and access (P) ----------------
n("P.noforce","Space","colonize","No obvious forced entry or struggle found by French, Veitch and Reichenbach (light snow on the ground); family dog was at a neighbour's",["FR","AR","WA","WI","CJ"],["access"])
n("P.locked","Space","detach","John told Arndt he personally checked every door and window that morning and all were locked; alarm unused for months; Patsy believed it locked at bedtime",["AR","WA","FR"],["access","statement-account"])
n("P.win","Space","colonize","Basement train-room window had a broken pane and was found open with a suitcase (normally stored elsewhere) and a glass shard beneath it; John saw it partly open again at about 10:00",["WO","DP","CJ"],["access","basement"])
n("P.well","Space","colonize","Undisputed in the civil record: leaves and packing peanuts cleared from the window sill in the well, green foliage tucked under the grate, matching debris on the basement floor and a leaf and a packing peanut in the cellar room; police showed a person could fit through",["WO"],["access","basement","outside-trace"])
n("P.winold","Space","detach","John told Arndt that evening he had kicked in that window 4-5 months earlier when locked out; investigators could not date the break",["AR","DP"],["access","basement","statement-account"])
n("P.web","Space","extract","A spider web was reported on the window-well grate outside; no public trace report exists for the window or the suitcase",["DP","CJ"],["access","basement"],tier=2)
n("P.pry","Space","extract","Sgt. Whitson noted an apparent less-weathered pry mark at the rear kitchen door jamb (29 Dec warrant, via CrimeTimelines)",["CT"],["access"])
n("P.latch","Space","colonize","Cellar room: windowless, farthest from the one basement stair, latched from the outside by a hook at the top of the door; found latched when checked early and again about 13:00",["FR","AR","WA","CJ","WI"],["access","basement"])
n("P.layout","Space","colonize","Three-storey home with several stairways; parents on the third floor, children on the second, back spiral stair to the kitchen; basement via a kitchen door",["WO","WA","CJ"],["access","acoustics"])
n("P.porch","Space","colonize","The door from JonBenet's room to the second-floor porch was locked and undamaged",["FR"],["access"])
n("P.keys","Space","colonize","Only three people outside the family held keys; the grown son was in Atlanta from 15 Dec",["WA","AR"],["access","knowledge"])
n("P.heard","Space","colonize","Both parents report hearing nothing unusual overnight",["FR","WA"],["acoustics","statement-account"])
n("P.light","Space","extract","Basement lights were on at about 06:15 and the kitchen-side butler door was found ajar; the court record notes no snow on the walkways, while Arndt records a light dusting of snow on the ground",["WO","AR"],["access","basement"])

# ---------------- Statements over time (S) ----------------
n("S.clothes","Statement","detach","Patsy said JonBenet was last seen in white long underwear and a red turtleneck; the body wore a white knit top",["FR","AR","DP"],["statement-account","scene-body"])
n("S.pine","Statement","detach","Parents said she was put to bed on arrival and neither recalled giving pineapple",["DP","WI"],["statement-account","kitchen-food"])
n("S.burke","Statement","detach","Parents said Burke slept until his father woke him after police came",["FR","DP"],["statement-account"])
n("S.audio","Statement","fail","Enhanced-audio claims of Burke's voice on the 911 tape are commentary, not part of the released record",["DP","CJ"],["statement-account"],tier=2)
n("S.read","Statement","detach","Court record: Patsy read only the first lines of the note before running to check the room; Arndt's report says she looked at the note and read it first",["WO","AR"],["statement-account","note-site"])
n("S.same","Statement","detach","Patsy was wearing the same outfit as the night before; the parents' clothing was only handed over more than a year later",["WO","DP"],["statement-account","handling"])
n("S.int","Statement","colonize","Formal parental interviews waited until 30 Apr 1997; second interviews declined Jan 1998; Patsy was sedated on 26 Dec and handwriting exemplars were slow",["CT","WI","AR"],["statement-account","handling"])
n("S.deny","Statement","colonize","Both parents consistently denied involvement; Burke was never a suspect per police and DA statements (1998-1999)",["WO","WI","LA"],["statement-account","legal"])

# ---------------- Legal / institutional (J) and context (C) ----------------
n("J.gj","Legal","detach","Grand jury voted true bills on both parents (Count IV(a) child abuse resulting in death; Count VII accessory); DA Hunter declined to sign; 4 of 18 pages released 2013; no charges, limitations lapsed",["GJ","WI","CJ"],["legal"])
n("J.lacy","Legal","colonize","9 Jul 2008 DA letter: the family, including John, Patsy and Burke, not considered suspects; to be treated as victims",["LA","CT","WI"],["legal","dna"])
n("J.later","Legal","extract","Later officials: Beckner (2015) called exoneration on one piece of evidence 'absurd'; DA Garnett (2016) said the letter was not legally binding",["WI"],["legal"])
n("J.wolf","Legal","detach","2003 federal civil ruling reviewed the evidence on both theories and granted summary judgment; Lacy later cited it as finding the evidence more consistent with an intruder than with Mrs. Ramsey (my copy of the order is cut off before its conclusion)",["WO","WI"],["legal"])
n("J.open","Legal","colonize","Boulder PD: open homicide; 21,016 tips, 1,000+ interviews; 2025 new/re-interviews and re-testing; no suspect named publicly",["BP","CJ"],["legal","open-data"])
n("C.std","Context","clear","The bodies above applied different standards: civil summary judgment, grand-jury probable cause, a DA's charging threshold",["WO","GJ","LA"],["legal"])
n("C.file","Context","clear","Most of the file is unreleased: about 40,000 reports and 2,500 items, the full grand-jury record, Cellmark 1997 results, raw lab data, 2023 review, 2025 retest results",["CJ","BP"],["open-data"])
n("C.proc","Context","clear","Early investigators had limited homicide experience; scene not sealed until the body was found; police chief later admitted mistakes (Oct 1997)",["WO","CT","WI"],["handling"])
n("C.people","Context","clear","JonBenet was 6; the household was her parents and brother (9); a Michigan trip was planned for the 26th",["WO","FR"],["timeline"])
