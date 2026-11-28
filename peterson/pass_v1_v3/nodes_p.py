# Claim nodes for the Peterson structural pass (speculative modeling only; no verdict).
# Each node: id, domain, role, text (neutral paraphrase of what the SOURCE says), quote (short exact excerpt,
# checked by verify_quotes.py against a saved local copy), qfile, src (public URLs), origin (when the assertion entered the record).
# role -> Run B Levy kind (labelled glue, no evidentiary meaning): record->colonize, challenge->detach,
#         disposition->clear, party->clear, open->extract, context->clear. Run A (primary) uses 'clear' for all.
S = "/workspace/oroboro-research/state_summary/peterson_pass/sources/"
J   = "https://law.justia.com/cases/california/supreme-court/2020/s132449.html"
CSC = "https://supreme.courts.ca.gov/sites/default/files/supremecourt/default/2022-08/S132449.pdf"
ORD = "https://www.stanislaus-da.org/pdf/statements/peterson_2026/Judge_Hill%27s_Order_Denying_Third_Habeas_Petition_04.27.26.pdf"
EX1 = "https://www.scottpetersonappeal.org/uploads/2/4/8/2/24829415/volume_1_-_exhibits_1-2_redacted_[file_stamped]_-_copy_2.pdf"
EX3 = "https://www.scottpetersonappeal.org/uploads/2/4/8/2/24829415/volume_4_-_exhibits_3-7_redacted_[file_stamped]_-_copy_2.pdf"
FS  = "https://www.stanislaus-da.org/pdf/statements/peterson_2026/PetersonFactSheet07.16.26.pdf"
DAPR= "https://www.stanislaus-da.org/pdf/news/2026/press-release-05-12-2026-SPeterson.pdf"
LAIP= "https://www.innocencela.org/press/los-angeles-innocence-project-to-appeal-judges-ruling-declining-to-review-new-evidence-supporting-scott-petersens-claim-of-actual-innocence"
LAT26="https://www.latimes.com/california/story/2026-04-29/scott-petersons-evidence-appeal-ruling"
LAT25="https://www.latimes.com/california/story/2025-07-09/why-is-the-innocence-project-trying-to-free-scott-peterson"
CBS12="https://www.cbsnews.com/news/tale-of-the-peterson-tapes/"
CBS16="https://www.cbsnews.com/news/peterson-tapes-amber-grills-scott/"
CNN = "https://www.cnn.com/2004/LAW/08/11/peterson.ctv/index.html"
E195D="https://pwc-sii.com/CourtDocs/Exhibits/P-195D.htm"
PWC = "http://www.pwc-sii.com/Research/Amber/AmberTimeline.htm"
FREYTR="https://pwc-sii.com/CourtDocs/Transcripts/Frey.htm"
PET15="https://scottpetersonappeal.org/uploads/2/4/8/2/24829415/petersonhabeas.pdf"
APPEAL="https://www.scottpetersonappeal.org/appeal-information.html"
MODBEE="https://www.modbee.com/news/local/crime/scott-peterson-case/peterson-preliminary-trial/article3096554.html"
BRUCE="https://pwc-sii.com/CourtDocs/Transcripts/PetersonBruce.htm"
CNNPRE="https://edition.cnn.com/2003/LAW/11/06/peterson.hearing/index.html"
PWCBOAT="https://pwc-sii.com/Research/scenes/boat.htm"
PEXH="http://pwc-sii.com/CourtDocs/Pexhibits.htm"
SBOAT="https://www.scottpetersonappeal.org/scotts-boat.html"
PWCPICK="http://www.pwc-sii.com/Research/scenes/pickup.htm"
PWCCOV="https://pwc-sii.com/Research/scenes/covena/cover.htm"
PWCPRE="https://pwc-sii.com/Timeline/Prelim.htm"
BLOG="http://pwc-consulting.blogspot.com/2012/01/december-27th-search-warrant-results.html"
PWCARR="https://pwc-sii.com/Timeline/arrest.htm"
CARDOC="http://pwc-sii.com/Media/car.htm"
RECNET="https://www.recordnet.com/story/news/2004/10/26/peterson-s-parents-take-stand/50684390007/"
OP, OR, X1, X3, FSF, DAF, WEB = S+"justia_opinion.txt", S+"order.txt", S+"exh1.txt", S+"exh3.txt", S+"factsheet.txt", S+"da_pr_0512.txt", S+"excerpts_web.txt"

N = []
def n(id, domain, role, text, quote, qfile, src, origin, note=""):
    N.append(dict(id=id, domain=domain, role=role, text=text, quote=quote, qfile=qfile, src=list(src), origin=origin, note=note))

# ---------------- TRIAL RECORD (as summarized by Cal. Supreme Court 2020; domain 'trial') ----------------
n("T.boat_buy","trial","record","Boat bought Dec 9, 2002 without its anchors; never registered; purchase not mentioned to family or friends (opinion's summary of prosecution evidence).",
  "bought it on December 9, without the anchors that came with the boat", OP, [J,CSC], "2004-06-01")
n("T.boat_search","trial","record","Computer searches Dec 7-8, 2002: boats for sale, boat ramps, nautical charts, currents and maps incl. the Brooks Island area (prosecution evidence per opinion).",
  "examining nautical charts, currents, and maps for the Berkeley Marina and San Francisco Bay, including the area around Brooks Island", OP, [J,CSC], "2004-06-01")
n("T.anchor","trial","record","A 'homemade anchor' made of concrete seen in the boat at the warehouse on Dec 24; no long rope.",
  "homemade anchor\" made of concrete in Peterson's boat, but no long rope", OP, [J,CSC], "2004-06-01")
n("T.cement","trial","record","Chunks of concrete in the boat cover; small chunks of cement and a claw hammer with cement powder in the truck bed.",
  "The boat cover had chunks of concrete in it.", OP, [J,CSC], "2004-06-01")
n("T.cement_trailer","trial","record","Order (p.46-47, as OCR'd): concrete debris in the boat cover 'matched both the homemade boat anchor and the concrete debris on his flatbed trailer'.",
  "matched both the homemade boat anchor and the concrete debris on his flatbed trailer", OR, [ORD], "2026-04-27", "OCR text of the Order; check original page 46-47")
n("T.cement_workbench","trial","record","Order (p.113, as OCR'd) and DA fact sheet: debris in the cover 'consistent with' the anchor and cement debris on a makeshift workbench at the warehouse.",
  "cement debris on the Petitioner's makeshift workbench at the", OR, [ORD,FS], "2026-04-27", "differs from p.46-47 wording (trailer vs workbench)")
n("T.hair","trial","record","Hair clamped in pliers under the boat seat; mtDNA of a fragment matched a reference sample from Sharon (Laci's mother), i.e. same maternal lineage; did not match Peterson. mtDNA shows maternal lineage, not an individual.",
  "its donor had the same maternal lineage as Sharon", OP, [J,CSC,ORD], "2004-06-01")
n("T.frey_lies","trial","record","Peterson told Frey he had never been married; Dec 15 said he would be in Europe; Dec 23 rented a private mailbox and called claiming to be in Maine; Dec 25 and Jan 3 denied an affair to police.",
  "Peterson initially told Frey he had never been married", OP, [J,CSC], "2004-06-01")
n("T.first_holiday","trial","record","Dec 9: Peterson told Frey he had been married but had 'lost' his wife and the holidays would be his first without her (Frey's account in opinion); Order (p.47) says this was the same day as the boat purchase.",
  "had in fact been married, but had \"lost\" his wife", OP, [J,CSC,ORD], "2004-06-01")
n("T.fishing_story","trial","record","Asked what he was fishing for he gave a blank look; angler-expert Cuanang testified Brooks Island was the wrong place for sturgeon; Peterson said he had never fished the Bay before.",
  "Brooks Island was the wrong place to seek sturgeon", OP, [J,CSC], "2004-06-01")
n("T.marina_trips","trial","record","GPS/surveillance showed at least five January trips (~90 miles each way) from Modesto to the Berkeley Marina, each in a different vehicle, short stays.",
  "at least five times in January, each time using a different vehicle", OP, [J,CSC], "2004-06-01")
n("T.post_actions","trial","record","After Dec 24: sold Laci's car (Jan 29), terminated warehouse lease, discussed selling house, converted nursery to storage; Apr 12 bought a car in his mother's name; at arrest ~$15,000 cash and two licences.",
  "The nursery for Conner was converted into storage space.", OP, [J,CSC], "2004-06-01")
n("T.april_explain","trial","challenge","Defense explanations at trial: mother's name used at her suggestion; cash reimbursed by his mother; brother's licence for golf-club discount.",
  "His use of his mother's name to purchase a car was at her suggestion", OP, [J,CSC], "2004-06-01")
n("T.dog_marina","trial","record","Trailing dog Trimble, given Laci's sunglasses at the Berkeley Marina on Dec 28, alerted along a path that ended at the water.",
  "Trimble alerted to Laci's scent along a path that led out onto a dock and ended at the water", OP, [J,CSC], "2004-06-01")
n("T.dog_limits","trial","record","Limits stated by the courts: trial judge excluded all other dog-scent evidence for lack of foundation and independent corroboration, admitting only the marina trailing; gasoline can make trailing 'extremely difficult'; corroboration was that remains washed ashore near the marina.",
  "except for evidence of scent trailing at the Berkeley Marina", OP, [J,CSC], "2004-06-01")
n("T.dog_defense","trial","challenge","Defense handler's dog (T.J.), given Laci's slipper at the marina on Dec 28, 'discovered no scent trail'.",
  "discovered no scent trail", OP, [J,CSC], "2004-06-01")
n("T.cheng","trial","record","Dr. Ralph Cheng (USGS hydrologist): estimated a location for Conner near the southern tip of Brooks Island, no likely location for Laci; divers at the target found nothing relevant.",
  "He was able to estimate a location for Conner near the southern tip of Brooks Island, but no likely location for Laci.", OP, [J,CSC], "2004-06-01")
n("T.bodies","trial","record","Apr 13-14, 2003: Conner found about a mile from Brooks Island's southern tip; Laci found at Point Isabel, south of Conner; no cause of death determinable for Laci.",
  "The location was just over a mile from the southern tip of Brooks Island.", OP, [J,CSC], "2004-06-01")
n("T.devore","trial","record","Dr. Greggory DeVore: from post-mortem bone growth estimated Conner's death between Dec 21 and Dec 24, 2002, average Dec 23.",
  "of death as falling between December 21 and December 24, with an average of December 23", OP, [J,CSC], "2004-06-01")
n("T.defense_ga","trial","challenge","Defense expert at trial: from ultrasounds and other evidence, Conner lived until after Christmas.",
  "Conner lived until after Christmas", OP, [J,CSC], "2004-06-01")
n("T.burglary_def","trial","challenge","Defense third-party theory: a burglary on the Petersons' street that week; a stranger asking for money; police follow-up questioned.",
  "a burglary had occurred on the Petersons' street the week of her disappearance", OP, [J,CSC], "2004-06-01")
n("T.no_forced","trial","record","Police found no forced entry at the house; nothing missing except one pair of earrings.",
  "there had been no forced entry at the house", OP, [J,CSC], "2004-06-01")
n("T.clothing","trial","record","Remains' residual fabric consistent with light capris (Amy's recollection); inconsistent with Peterson's account of black pants.",
  "who told police that Laci was wearing black pants", OP, [J,CSC], "2004-06-01")
n("T.boat_stability","trial","record","Prosecution introduced the boat maker's stability tests and photographs of a DA's-office employee at similar stage of pregnancy fitting in the boat.",
  "the prosecution introduced stability tests the boat model underwent", OP, [J,CSC], "2004-06-01")
n("T.boat_video","trial","challenge","Defense video of a weighted-dummy demonstration in which the boat sank was excluded by the trial court (upheld in 2020).",
  "the trial court excluded the video", OP, [J,CSC], "2004-06-01")
n("T.finances","trial","record","Prosecution: expenses high relative to income; company never profitable; Laci's inherited jewelry appraised at over $100,000.",
  "The Petersons' expenses were high in relation to their current income.", OP, [J,CSC], "2004-06-01")
n("T.finances_def","trial","challenge","Defense financial expert: the company and the Petersons were reasonably financially healthy.",
  "reasonably financially healthy", OP, [J,CSC], "2004-06-01")
n("T.verdict","trial","context","Jury convicted (1st-degree murder of Laci, 2nd-degree of Conner); Cal. Supreme Court (Aug 24, 2020) affirmed guilt-phase judgment and reversed the death sentence.",
  "We reject Peterson's claim that he received an unfair trial as to guilt and thus affirm his convictions for murder.", OP, [J,CSC], "2020-08-24")

# ---------------- AMBER FREY PHONE / RECORDING EVIDENCE (t108u) ----------------
n("F.nov19_records","phone","record","Frey's cell records (Def. Exh. 5O) and the Jacobson chart (People's 207F), as reproduced on an advocacy-hosted page, show Frey called Peterson three times on Nov 19, 2002 before they met Nov 20.",
  "4:27 p.m. Amber called Scott Cell 1 <4m>", WEB, [PWC], "2004-06-01", "secondary copy of exhibits; official exhibits not retrieved")
n("F.call_records","phone","record","Exhibits listed: People's 207F (chart of all Peterson-Frey calls); Defense 5O (84-page Frey cell record, Nov 1, 2002-Feb 24, 2003); Defense 5N (65 calls Frey placed to a Fresno PD detective, Nov 5, 2002-Feb 19, 2003). Purpose of 5N not established by sources read.",
  "Chart shows date, time, and duration of the 65 calls Amber Frey placed to Richard Byrd", WEB, [PWC], "2004-06-01", "secondary copy")
n("F.frey_cell_only","phone","record","Frey testified her cell phone was her only phone in Nov 2002 (no home phone).",
  "Was the cell phone the only phone that you had?", WEB, [FREYTR], "2004-08-10", "secondary copy of transcript")
n("F.police_contact","phone","record","Dec 30, 2002: Frey contacted police after a friend told her Peterson was connected to the disappearance; she agreed to cooperate and tape future calls.",
  "Frey agreed to cooperate and tape future calls from Peterson", OP, [J,CSC,PET15], "2004-08-10")
n("F.recorder","phone","record","Police-supplied recording device; AP/CBS report 'more than 300 calls' recorded; the Jacobson chart lists roughly three dozen calls entered as exhibits (Dec 16, 2002-Feb 19, 2003).",
  "more than 300 calls between Peterson and Frey were recorded", WEB, [CBS16,PWC], "2004-08-16", "count reported by media; not confirmed in a court record I read")
n("F.maine_calls","phone","record","Dec 23 Peterson called Frey claiming to be in Maine duck hunting; again Christmas Day 'supposedly still from Maine' (opinion).",
  "claiming to be in Maine duck hunting with his father", OP, [J,CSC], "2004-08-10")
n("F.nye_paris","phone","record","Dec 31, 2002 recorded call(s): Peterson said he was near the Eiffel Tower at a New Year's celebration (transcript of a 3:05 pm call; also a call before the vigil per CNN/opinion); played at trial Aug 2004.",
  "near the Eiffel Tower and the New Year's celebration is unreal", WEB, [J,E195D,CBS12,CNN], "2004-08-11", "opinion says he called 'from a vigil'; CNN says 'minutes before' it; exact times differ across sources")
n("F.jan6_admission","phone","record","Jan 6, 2003 recorded call: Peterson told Frey he was married and had been in Modesto the whole time; per CBS, 'I have lied to you that I've been traveling'.",
  "I have lied to you that I've been traveling", WEB, [J,CBS16], "2004-08-16")
n("F.recorded_admission","phone","record","Order (p.46-47) cites 'his recorded statement to Frey admitting that he told her weeks prior to Laci's disappearance that he had lost his wife'. Which recorded call is meant is not identified in the sources I read.",
  "recorded statement to Frey admitting that he told her weeks prior", OR, [ORD], "2026-04-27", "specific call not identified")
n("F.wiretap","phone","record","Authorized wiretap of Peterson's phone: evidence he took days to follow up on a Washington sighting while telling others he had done so at once (opinion). Warrant date Jan 10, 2003 appears only in an advocacy compilation.",
  "authorized wiretap of Peterson's phone", OP, [J,CSC,PWC], "2004-06-01", "wiretap date secondary only")
n("F.motive_closing","phone","challenge","Prosecutor's closing, as quoted in the 2015-era defense petition: 'I don't think [Scott] killed Laci Peterson to go marry Amber Frey' (109 RT 20209); Frey represented 'freedom'.",
  "I don't think [Scott] killed Laci Peterson to go marry Amber Frey", WEB, [PET15,PWC], "2004-11-01", "quoted second-hand from a defense document")
n("F.advocacy_claim","phone","challenge","Advocacy compilation argues: 'The State also failed to produce any incriminating statements made by Scott to Amber.' (a characterization, not a court finding)",
  "The State also failed to produce any incriminating statements made by Scott to Amber.", WEB, [PWC], "2015-03-01", "advocacy site; blog dated Mar 2015")
n("D.order_frey","disposition","disposition","Order (p.47): Peterson's statements predicting Laci's disappearance were 'powerful evidence of pre-planning'; lies about the affair 'evidence of consciousness of guilt'.",
  "powerful evidence of pre-planning", OR, [ORD,DAPR], "2026-04-27")

# ---------------- POST-CONVICTION CLAIMS ----------------
n("P.hab2015","claim","challenge","First habeas petition filed Nov 23, 2015 in the Cal. Supreme Court (fetal-age and Cheng/hydrology claims supported by Jeanty, Feagin and Cheng declarations).",
  "Petitioner filed his first habeas petition in the California Supreme Court on November 23, 2015.", OR, [ORD], "2015-11-23")
n("P.hab2015_ruling","claim","disposition","Cal. Supreme Court ruled on the first petition on Oct 14, 2020 (case S230782); the Order says it 'reviewed and rejected' the fetal-age and Cheng claims on the merits. I did not read that 2020 ruling itself.",
  "The California Supreme Court reviewed and rejected this claim on the merits.", OR, [ORD], "2020-10-14", "second-hand via the 2026 Order")
n("P.jeanty","claim","challenge","Dr. Jeanty's 2015-petition declaration (as described in the Order): DeVore used the incorrect formula; with the 'correct' formula death was Jan 3, 2003; he could have so testified at trial.",
  "Dr. DeVore had used the incorrect formula to calculate the date of Conner's death", OR, [ORD], "2015-11-23")
n("P.devore_1984","claim","challenge","Claim: DeVore relied on equations from a 1984 article (Jeanty et al.) from a 1979-80 cross-sectional study (Doubilet Exh. 1); the Order says Jeanty said the formula came from one 1984 study and he should have applied another 1984 study.",
  "data and equations published in a 1984 article by Dr. Philippe Jeanty", X1, [EX1,ORD], "2025-08-04")
n("P.doubilet","claim","challenge","Dr. Peter Doubilet declaration (Claim 1): newer fetal-growth studies place Conner's death between Dec 28, 2002 and Jan 5, 2003, versus DeVore's Dec 23.",
  "died between December 28, 2002 and January 5, 2003", OR, [ORD,EX1,LAT25], "2025-08-04")
n("P.doubilet_same","claim","disposition","Order: Doubilet's opinion 'mostly reiterate[s] or at best elaborate[s]' Jeanty's; Doubilet acknowledges Jeanty's conclusion is similar; petitioner's reply says it is 'the underlying scientific data that is new, not the methodology'.",
  "Dr. Jeanty's conclusion about the date of Conner's death is similar to mine", OR, [ORD], "2026-04-27")
n("P.devore_leaf","claim","challenge","Investigator Leaf's declaration (Dec 2024 interview): DeVore said it 'would have been better' if he had the NICHD 2022 study at trial; the Order finds this does not meet the statutory definition of repudiation.",
  "it would have been better", OR, [ORD], "2025-08-04")
n("P.feagin","claim","challenge","Dr. Feagin (Delft3D-FLOW, actual historic wind/tide/inflow data): Cheng's anchor point 'unlikely'; most probable origin 'south of Point Isabel, around the Albany Bulb'; could not produce tracks from two alternate sites.",
  "the most probable anchoring location for the bodies prior to their discovery", X3, [EX3,ORD,LAT25], "2025-08-04")
n("P.feagin15","claim","challenge","Feagin 2015-petition declaration (per Order): bodies could have originated from three locations, one 'at least marginally consistent' with Cheng's; two others also plausible; Cheng's testimony 'scientifically unreliable'.",
  "marginally consistent", OR, [ORD], "2015-11-23")
n("P.cheng_decl","claim","challenge","Cheng's declaration (per Order): unknown when bodies started moving, so origin cannot be pinpointed with high probability; bodies could have been placed 'anywhere along the two-mile vector path'.",
  "anywhere along the two-mile vector path", OR, [ORD], "2015-11-23")
n("P.laci_boat","claim","challenge","Claim 6: handwriting-expert evidence that Laci wrote an anchor-price note, to show she knew of the boat and undercut secrecy; the Order notes the prosecutor's rebuttal conceded jurors might find Laci knew.",
  "authorship would show her awareness of the boat purchase", OR, [ORD], "2025-08-04")
n("P.burglary","claim","challenge","Claim that Medina-area burglars (and an orange van) were responsible; DA fact sheet quotes the Order as finding the theory 'speculative, at best'.",
  "speculative, at best", FSF, [FS], "2025-08-04", "from the DA's fact sheet summarizing the Order")
n("P.hab2025","claim","challenge","Third habeas petition, 14 claims incl. actual innocence, filed Aug 4, 2025 in San Mateo Superior Court (replacing claims 2-19 from the Court of Appeal).",
  "Petitioner's August 4, 2025 habeas corpus petition", OR, [ORD,APPEAL,DAPR], "2025-08-04")

# ---------------- DISPOSITIONS / PARTY STATEMENTS / OPEN ----------------
n("D.order_all","disposition","disposition","Judge Elizabeth M. Hill, San Mateo Superior Court, Apr 27, 2026 (Case SC055500A / HC-3201): declined to issue an order to show cause and denied all claims; found barred claims not within the actual-innocence exception.",
  "declines to issue an order to show cause and denies all claims", OR, [ORD,DAPR,LAT26], "2026-04-27")
n("D.order_doubilet","disposition","disposition","Order on Claim 1: not new; Miller bar applies; Doubilet 'merely repeats and elaborates upon the same contested theories that existed at the time of trial'.",
  "merely repeats and elaborates upon the same contested theories", OR, [ORD,LAT26], "2026-04-27")
n("D.order_feagin","disposition","disposition","Order on Claim 2: Feagin 'reaches the same conclusion in his 2025 declaration as he did in his earlier declaration'; no change of facts; Miller bar applies.",
  "reaches the same conclusion in his 2025 declaration as he did", OR, [ORD], "2026-04-27")
n("D.order_actual","disposition","disposition","Order: the court 'remains unpersuaded that Petitioner has stated a prima facie claim for relief on the basis of actual innocence'; also 'relevant only to an issue already disputed at trial'.",
  "remains unpersuaded that Petitioner has stated a prima facie claim", OR, [ORD,DAPR], "2026-04-27")
n("D.laip","party","party","LAIP (Apr 28, 2026): disagrees with the ruling 'on every level', says exculpatory evidence was disregarded as 'inadmissible', intends to file in a higher court.",
  "We disagree with and are disappointed by the court's ruling on every level", WEB, [LAIP], "2026-04-28")
n("D.da","party","party","Stanislaus DA (May 12, 2026): ruling shows the arguments were 'recycled, repackaged and rebranded'; the defense team has vowed to challenge the ruling.",
  "recycled, repackaged and rebranded arguments", DAF, [DAPR], "2026-05-12")
n("O.appeal","open","open","Open: no public confirmation found that an appeal/petition from the Apr 27 ruling was actually filed; DA release says a separate Juror 7 matter was pending in the Cal. Supreme Court as of May 12, 2026.",
  "One matter remains pending before the California Supreme Court", DAF, [DAPR,LAIP], "2026-05-12")
n("O.no_data","open","open","Open: none of Caitlyn's materials contain fetal-biometry, tide/current, or phone-record data; the pass therefore processes claims as text nodes and computes no case numbers.",
  "", None, [], "2026-11-28")

# ---------------- VEHICLES, TRAILER, BOAT (t109u) ----------------
n("V.boat_spec","vehicle","record","Boat: a 14-foot aluminum fishing boat (sold to Peterson Dec 9, 2002). Make/model 'Gamefisher' (Sears Gamefisher) appears only in advocacy-hosted exhibit lists; not confirmed in a court opinion I read.",
  "did you used to own a 14 foot aluminum fishing boat?", WEB, [BRUCE,PWCBOAT,PEXH], "2004-07-07", "make/model from secondary exhibit list")
n("V.boat_purchase","vehicle","record","Purchase: seller advertised after Thanksgiving 2002 (asking $1,500); Peterson arranged to buy Dec 8 and bought Dec 9 (opinion; defense-side site); reported price $1,400 cash (14 $100 bills, per the seller via CNN's preliminary-hearing report).",
  "paid for it with 14 $100 bills", WEB, [CNNPRE,BRUCE,PWCBOAT], "2003-11-06", "price figure from CNN/seller; advocacy page says $1,400 cash")
n("V.boat_anchor_origin","vehicle","record","Order: the boat was sold without an anchor because the seller wanted to keep his anchor for his next boat (trial testimony, 62 RT 12155).",
  "it didn't include an anchor because Bruce Peterson wanted to keep", OR, [ORD], "2004-06-01")
n("V.boat_towed","vehicle","record","Order p.113: trial evidence was that Peterson said he went to the Berkeley Marina to fish with 'the aluminum boat towed by a trailer'; the seller identified photos of how the cover secures during towing.",
  "the aluminum boat towed by a trailer", OR, [ORD], "2026-04-27")
n("V.trailer_boat","vehicle","record","A trailer used to transport the boat is listed as People's Exhibit 300 (advocacy-hosted exhibit list); whether the $1,500 price included the trailer was asked at trial but the answer is not in the excerpt I read.",
  "300: The trailer used to transport the boat", WEB, [PEXH,BRUCE], "2004-07-07", "trailer inclusion in sale unconfirmed")
n("V.boat_storage","vehicle","record","Boat stored at Peterson's leased company warehouse in Modesto; on Dec 24 he took Det. Brocchini there; Laci visited the warehouse Dec 20 (Order).",
  "company warehouse where he stored a boat", OP, [J,CSC,ORD], "2004-06-01", "warehouse is in Modesto (about 90 miles from the marina); no street address used")
n("V.boat_reg_defense","vehicle","challenge","Defense-side site: Peterson used his own name and address with the seller, filed with the DMV on 12-9-02 -- vs. the opinion's statement that he 'never registered the boat'. Not reconciled in the sources read (a seller's notice of transfer is not necessarily a registration).",
  "This information was filed with the DMV on 12-9-02.", WEB, [SBOAT], "2015-03-01", "defense-side assertion; conflicts with opinion wording")
n("V.trailer_rings","vehicle","record","Defense-side site reports Det. Brocchini testified to 'distinct rings' on the trailer at the warehouse (the prosecution's 'anchor factory' idea); the Order's recital of the prosecution's argument uses 'flatbed trailer' wording.",
  "Detective Brochinni said there were 'distinct rings' on the trailer.", WEB, [SBOAT,ORD], "2004-06-01", "second-hand via defense-side site; not in a court document I read")
n("V.concrete_defense","vehicle","challenge","Defense-side account: concrete on the trailer was left from September fence work (competitor and friend saw posts/concrete; 60-lb bags returned unused). The page dates the return 'Nov 1, 2003', which cannot be right for a Dec 2002 case -- likely 2002.",
  "he returned three unused bags of concrete to Lowe's on November 1, 2003.", WEB, [SBOAT], "2015-03-01", "defense-side assertion with a date typo")
n("V.truck","vehicle","record","Peterson's truck: opinion calls it 'Peterson's truck' (cab: fishing rod, lures receipt; bed: umbrellas/tarp, cement chunks, claw hammer with cement powder; small blood spots he explained as a hand cut). Make/model (2002 Ford F-150 4x4) comes only from an advocacy-hosted exhibit compilation.",
  "2002 Ford F-150 4x4 Pickup truck", WEB, [PWCPICK,J], "2004-06-01", "make/model second-hand")
n("V.jan_vehicles","vehicle","record","Opinion: January marina trips in different vehicles: gray Subaru (Jan 5), red Honda (Jan 6), white pickup (Jan 9), Laci's Land Rover (Jan 26), rented Dodge Dakota (Jan 27); Jan 29 he sold 'Laci's car' trading it in for a Dodge Dakota pickup. The opinion does not say whether 'Laci's car' and the Land Rover are the same vehicle.",
  "he drove there in a gray Subaru", OP, [J,CSC], "2004-06-01")
n("V.mercedes","vehicle","record","Apr 12, 2003: bought a car in his mother's name for $3,600 cash (opinion). A used Mercedes-Benz per AP; '1984 Mercedes-Benz 500SEC, maroon' from advocacy-hosted pages (one reproduces a Court TV list).",
  "bought a car using his mother's name", OP, [J,CSC,RECNET,PWCARR,CARDOC], "2004-06-01", "model/year secondary")
n("V.truck_sold","vehicle","challenge","Defense explanations: (opinion) using his mother's name was at her suggestion, to avoid impound; (AP) another son was going to buy Peterson's pickup. (Only the AP pickup-sale point was read from the excerpt.)",
  "Jackie Peterson said another son was going to buy Scott Peterson's pickup", WEB, [RECNET], "2004-10-26")
# ---------------- TARPS / COVER (t110u) ----------------
n("TA.truck_dec24","tarp","record","Dec 24 evening: Det. Brocchini saw 'large patio umbrellas and a tarp in the truck bed' (opinion); Modesto Bee: a blue tarp wrapped around umbrellas, against the tailgate; Peterson said he meant to drop the umbrellas at the warehouse but forgot.",
  "saw large patio umbrellas and a tarp in the truck bed", OP, [J,CSC,MODBEE], "2004-06-01")
n("TA.two_items","tarp","record","Order p.113 wording: 'Both the cover and the blue tarp were observed by police in the bed of Petitioner's truck on the night he reported Laci Peterson missing'; an advocacy-hosted summary of the preliminary hearing says umbrellas in a blue tarp with the brown canvas boat cover 'bunched up'. The opinion mentions one tarp.",
  "Both the cover and the blue tarp were observed by police in the bed", OR, [ORD,PWCPRE], "2026-04-27", "one tarp (opinion) vs cover + tarp (Order)")
n("TA.moved","tarp","record","Three days later (search warrant, Dec 27) the umbrellas were in the back yard (Modesto Bee); police found the boat cover and a blue tarp in backyard sheds (opinion).",
  "The umbrellas were in the back yard of the Petersons' Co-vena Avenue home three days later", WEB, [MODBEE,J,BLOG], "2004-06-01", "'overhang between the north and south sheds' details are from an advocacy blog quoting testimony")
n("TA.cover_gas","tarp","record","Boat cover found under a leaking gas blower; Order: witnesses testified to a wet stain and a gas odor so strong it was aired over a fence before transport; criminalist noted lingering odor. Opinion: cover 'smelling heavily of gasoline'; gasoline makes scent trailing 'extremely difficult'.",
  "Witnesses testified to a wet stain on the cover and an odor of gas", OR, [ORD,J,CSC,PWCCOV], "2004-06-01")
n("TA.cover_tests","tarp","record","Order: lack of blood, urine or feces on the boat cover 'was presented at trial and not discovered after trial'; cover seized and forensically tested before trial.",
  "evidence of blood, urine, or feces on the boat cover was presented at trial", OR, [ORD,PWCCOV], "2004-06-01")
n("TA.theory","tarp","record","Prosecution theory (opinion): Laci's body wrapped in a tarp in the truck bed, covered with the umbrellas, driven to the warehouse and moved to the boat; later the boat cover put under a leaky gas blower so any scent would be obscured.",
  "He wrapped Laci's body in a tarp in the bed of his truck, covered her with the patio umbrellas", OP, [J,CSC], "2004-06-01")
n("TA.cover_boat_use","tarp","record","Prosecution argument that the boat cover concealed the body on the drive to the marina; Order: 'a reasonable inference from the admitted trial evidence' (seller: boat sold with a cover).",
  "was a reasonable inference from the admitted trial evidence", OR, [ORD], "2026-04-27")
n("P.claim12","claim","challenge","Claim 12 (2025 petition): prosecutor's boat-cover argument was false; Peterson's declaration says he did not use the cover driving to the marina; also tie-down loop condition, red paint/wood fragments on the boat side, and untested 'End of Ramp' signs at the marina dock.",
  "he did not use the boat cover when driving to the Berkeley Marina", OR, [ORD], "2025-08-04")
n("D.order_claim12","disposition","disposition","Order on Claim 12: procedurally barred by the Dixon rule; the facts pled are not 'new evidence' (known or available at trial); on the merits no prima facie showing.",
  "procedurally barred by the Dixon rule without good cause", OR, [ORD], "2026-04-27")
