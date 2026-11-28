# Public variables ADDED for the sandbox run (t118u). Every one is quoted from the Cal. Supreme Court 2020 opinion
# (People v. Peterson, S132449) as saved locally; quotes are checked by verify_added.py. Neutral paraphrase only.
J   = "https://law.justia.com/cases/california/supreme-court/2020/s132449.html"
CSC = "https://supreme.courts.ca.gov/sites/default/files/supremecourt/default/2022-08/S132449.pdf"
OP  = "/workspace/oroboro-research/state_summary/peterson_pass/sources/justia_opinion.txt"
N = []
def n(id, text, quote): N.append(dict(id=id, domain="added", role="record", text=text, quote=quote, qfile=OP, src=[J, CSC], origin="2004-06-01", note="added t118u"))
n("X.golf_plan", "Dec 23: Peterson volunteered to pick up a gift basket the next day because he 'was going to be golfing nearby'; on Dec 24 evening he said he had changed his mind and gone fishing instead.",
  "as he was going to be golfing nearby")
n("X.dec23_call", "Dec 23 night: Laci and her mother spoke on the phone and confirmed dinner plans for Christmas Eve.",
  "spoke on the phone and confirmed that Laci and Peterson would join")
n("X.dog_1018", "Dec 24, 10:18 am: a neighbor saw the family dog wandering on the street wearing his leash; Peterson's truck was gone, Laci's car still in the driveway.",
  "wandering unaccompanied on the street, wearing his leash")
n("X.marina_receipt", "Dec 24: Peterson handed police a Berkeley Marina parking receipt showing entry at 12:54 pm.",
  "Berkeley Marina parking receipt that indicated Peterson had entered at 12:54 p.m.")
n("X.jacket_dry", "Peterson said he put a camouflage jacket on when it started raining; when the detective saw it in the truck a few hours later it was dry.",
  "The camouflage jacket, when Detective Brocchini saw it in Peterson’s truck a few hours later, was dry.")
n("X.cell_messages", "On the way back from the marina Peterson called the home phone and left two messages on Laci's cell phone; when played, only one voice message from him was found.",
  "only one voice message from Peterson was found")
n("X.home_timing", "Dec 24: neighbors reported the truck absent at 4:05 pm and back by 5:30 pm; around 5:15 pm Peterson called Laci's mother and described Laci as 'missing'.",
  "Neighbors reported Peterson’s truck still absent at 4:05 p.m., but back by 5:30 p.m.")
n("X.washer", "Dec 24 evening: the detective found wet towels on the washing machine; Peterson said he had taken them out to wash the clothes he wore that day.",
  "He found wet towels on top of the washing machine.")
n("X.late_fishing", "Dec 24 evening at the park, told what time Peterson had gone fishing, a family member suggested it was an unusually late time to be fishing.",
  "unusually late time to be fishing")
n("X.frey_met", "Frey and Peterson's first date was Nov 20, 2002; on Dec 6 a friend of Frey's discovered he was married and gave him until Dec 9 to tell her.",
  "first date on November 20")
n("X.duct_tape", "Apr 14, 2003: Laci's body, found at Point Isabel, had barnacles and duct tape on it.",
  "barnacles and duct tape on it")
n("X.galloway", "Forensic anthropologist (Dr. Galloway) testified Laci had been in the water three to six months.",
  "three to six months")
