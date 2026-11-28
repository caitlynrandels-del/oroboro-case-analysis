"""Sandbox variables + relations (t118u). SPECULATIVE MODELING ONLY.
Variables = all sourced nodes from peterson_pass/nodes_p.py + 12 added opinion-quoted variables + 6 place variables.
domain/role tags from the old pass are KEPT FOR REPORTING ONLY and never enter the pipeline (no claim-vs-counter-claim framing).
Relations are generated, not hand-picked:
  shared_object / shared_place  : the same lexicon token occurs in both variables' text+quote (token dropped if it occurs in >30% of variables)
  shared_window                 : both variables' text names a date inside the same event window (dates parsed from text)
  shared_source                 : both list the same public URL, for URLs listed by 2..10 variables (denser URLs carry no signal)
  shared_filing                 : the Order/opinion states one item was filed with / contained in the other (old 'provenance' edges)
  stated_support / stated_contradict : a source itself states the two corroborate / dispute each other (old support/contradict edges whose
                                  basis is source-stated; edges whose basis says 'derived' or 'timeline overlap only' are dropped)
"""
import re, sys
sys.path.insert(0, "/workspace/oroboro-research/state_summary/peterson_pass"); sys.path.insert(0, "/workspace/oroboro-research/peterson_sandbox")
import nodes_p, edges_p, added_nodes
J = added_nodes.J; OSM = "https://www.openstreetmap.org/copyright"
PLACES = [("G.berkeley_marina", "Berkeley Marina (place variable)"), ("G.brooks_island", "Brooks Island (place variable)"),
          ("G.point_isabel", "Point Isabel (place variable)"), ("G.albany_bulb", "Albany Bulb (place variable)"),
          ("G.warehouse", "Peterson's leased warehouse, Modesto (place variable)"), ("G.home", "Peterson house, Modesto (place variable)")]
OBJ = dict(boat=r"\bboat", anchor=r"anchor", concrete=r"concrete|cement", trailer=r"trailer", truck=r"truck|pickup", tarp=r"tarp",
    boat_cover=r"\bcover\b", umbrellas=r"umbrella", hair=r"\bhair\b|pliers", dog_scent=r"\bdogs?\b|scent|trailing|McKenzie|Trimble",
    phone=r"phone|\bcalls?\b|called|recorded|recording|wiretap|voice message|messages|Jacobson", fetal_age=r"fetal|DeVore|Doubilet|Jeanty|ultrasound|bone growth|NICHD|formula|1984 (article|study)",
    hydrology=r"\bcurrents?\b|hydrolog|Cheng|Feagin|Delft3D|tide|anchor point|origin(ated)? (south|from)", remains=r"\bremains\b(?! (unpersuaded|pending))|bodies|\bbody\b|barnacle",
    other_vehicles=r"Subaru|Honda|Land Rover|Mercedes|rented|\bcar\b|vehicle", computer=r"computer", finances=r"financ|jewel|income|expenses",
    burglary=r"burglar|\bvan\b|forced entry|stranger", clothing=r"jacket|wash|towel|laundry|clothes|pants|capris|fabric|clothing",
    gasoline=r"\bgas\b|gasoline|blower", handwriting=r"handwriting|anchor-price", fishing=r"\bfish|lure|sturgeon|angler",
    mailbox=r"mailbox", duct_tape=r"duct tape", golf=r"golf", frey=r"Frey", juror=r"Juror")
PLACE = {"G.berkeley_marina": r"Berkeley|marina", "G.brooks_island": r"Brooks Island", "G.point_isabel": r"Point Isabel",
         "G.albany_bulb": r"Albany", "G.warehouse": r"warehouse|workbench", "G.home": r"\bhome\b(?! phone)|\bhouse\b|residence|back ?yard|\bsheds?\b|driveway"}
PLACE_EXTRA = dict(modesto=r"Modesto", maine=r"Maine", europe=r"Paris|Eiffel|Europe", washington_state=r"Washington", sf_bay=r"\bBay\b")
MON = dict(jan=1, feb=2, mar=3, apr=4, may=5, jun=6, jul=7, aug=8, sep=9, oct=10, nov=11, dec=12)
def windows(text):
    out = set(); t = text
    for m in re.finditer(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2})(?:\s*[-–]\s*\d{1,2})?(?:,?\s+(\d{4}))?", t):
        mo = MON[m.group(1).lower()]; d = int(m.group(2)); y = int(m.group(3)) if m.group(3) else (2002 if mo >= 11 else 2003)
        out.add(win(y, mo, d))
    for m in re.finditer(r"\b(January|February|March|April)\b(?!\s+\d)", t): out.add(win(2003, MON[m.group(1)[:3].lower()], 15))
    if re.search(r"Christmas Eve|Christmas Day", t): out.add("W2_dec20_25_2002")
    if re.search(r"New Year", t): out.add("W3_dec26_31_2002")
    if re.search(r"Thanksgiving", t): out.add("W1_nov_dec19_2002")
    for m in re.finditer(r"\b(20(0[4-9]|1\d|2\d))\b", t): out.add(win(int(m.group(1)), 6, 1))
    out.discard(None); return out
def win(y, mo, d):
    if y == 2002 and mo == 11: return "W1_nov_dec19_2002"
    if y == 2002 and mo == 12: return "W1_nov_dec19_2002" if d < 20 else ("W2_dec20_25_2002" if d <= 25 else "W3_dec26_31_2002")
    if y == 2003 and mo <= 2: return "W4_jan_feb_2003"
    if y == 2003: return "W5_mar_dec_2003"
    if y == 2004: return "W6_trial_2004"
    if 2005 <= y <= 2020: return "W7_2005_2020"
    if y >= 2021: return "W8_2021_2026"
    return None

def build():
    V = [dict(n) for n in nodes_p.N] + [dict(n) for n in added_nodes.N]
    V += [dict(id=i, domain="place", role="place", text=t, quote=None, qfile=None, src=[J, OSM], origin="2004-06-01", note="place variable") for i, t in PLACES]
    ids = [v["id"] for v in V]; M = len(V)
    blob = {v["id"]: v["text"] + " " + (v["quote"] or "") for v in V}
    tags = {i: dict(obj=set(), place=set(), win=set()) for i in ids}
    for i in ids:
        for k, rx in OBJ.items():
            if re.search(rx, blob[i], re.I): tags[i]["obj"].add(k)
        for k, rx in {**PLACE, **PLACE_EXTRA}.items():
            if re.search(rx, blob[i], re.I if k.startswith("G.") else 0): tags[i]["place"].add(k)
        tags[i]["win"] = windows(v_text(V, i))
    for gid, _ in PLACES: tags[gid]["place"].add(gid)
    R = []; dropped = {}
    def pairwise(kind, key):
        inv = {}
        for i in ids:
            for t in tags[i][key]: inv.setdefault(t, []).append(i)
        for t, mem in sorted(inv.items()):
            if len(mem) > 0.30 * M: dropped[(kind, t)] = len(mem); continue
            for a in range(len(mem)):
                for b in range(a + 1, len(mem)): R.append(dict(a=mem[a], b=mem[b], type=kind, basis=f"{key}:{t}"))
        return inv
    inv_obj = pairwise("shared_object", "obj"); inv_place = pairwise("shared_place", "place"); inv_win = pairwise("shared_window", "win")
    inv_src = {}
    for v in V:
        if v["domain"] == "place": continue
        for s in set(v["src"]): inv_src.setdefault(s, []).append(v["id"])
    for s, mem in sorted(inv_src.items()):
        if not (2 <= len(mem) <= 10): dropped[("shared_source", s)] = len(mem); continue
        for a in range(len(mem)):
            for b in range(a + 1, len(mem)): R.append(dict(a=mem[a], b=mem[b], type="shared_source", basis=f"src:{s}"))
    for e in edges_p.E:
        nt = e["note"].lower()
        if e["type"] == "provenance": R.append(dict(a=e["a"], b=e["b"], type="shared_filing", basis=e["note"]))
        elif e["type"] in ("support", "contradict"):
            if "derived" in nt or "overlap only" in nt: dropped[("stated", e["a"] + "~" + e["b"])] = "derived/overlap-only"; continue
            R.append(dict(a=e["a"], b=e["b"], type="stated_" + e["type"], basis=e["note"]))
    return V, R, tags, dropped
def v_text(V, i):
    for v in V:
        if v["id"] == i: return v["text"] + " " + (v["quote"] or "")

if __name__ == "__main__":
    V, R, tags, dropped = build()
    from collections import Counter
    print(len(V), "variables", len(R), "relations", Counter(r["type"] for r in R))
    print("dropped dense tokens/sources:", {k: v for k, v in dropped.items() if k[0] != "shared_source" or v > 10})
    pairs = {}
    for r in R: pairs.setdefault(tuple(sorted((r["a"], r["b"]))), set()).add(r["type"])
    print("distinct pairs", len(pairs))
    for i in [v["id"] for v in V][:200]: print(i, sorted(tags[i]["obj"]), sorted(tags[i]["place"]), sorted(tags[i]["win"]))
