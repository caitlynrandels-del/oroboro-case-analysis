"""Case loaders: turn the existing node/edge data (reused unchanged) + coordinates + time intervals into a tank 'Case'."""
import sys, os, json, math
import numpy as np
from datetime import datetime
R = "/workspace/oroboro-method/repos/"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo_ramsey as GR, wires as WI

class Case: pass

# =========================== RAMSEY ===========================
RAMSEY_PLACE = {  # node -> room key (see geo_ramsey); None -> floats in the water (no anchor)
 "O.pad": "m_hall_pads_C", "O.false": "m_hall_pads_C", "O.pen": "m_phone_desk", "O.brush": "b_tote", "O.cord": "b_cellar_A", "O.tapecord": "b_cellar_A", "O.flash": "m_flash_D",
 "O.bowl": "m_kitchen_table", "O.bowlprint": "m_kitchen_table", "O.gown": "b_cellar_A", "O.blanket": "b_cellar_A", "O.shoe": "b_cellar_A", "O.palm": "b_cellar_doorB",
 "O.items": "s_guest_melinda", "O.bed": "s_jb_room", "O.garland": "m_spiral_B",
 "T.last": "s_jb_room", "T.note": "m_spiral_B", "T.noteloc": "m_rear_door", "T.911": "m_phone_desk", "T.open": "s_jb_room", "T.french": "b_cellar_doorB", "T.white": "b_cellar_doorB",
 "T.j10": "b_windowE", "T.found": "b_cellar_A", "T.handled": "m_living", "T.rigor": "m_living", "T.nocall": "m_phone_desk", "T.scream": "m_kitchen", "T.burke": "s_burke_room",
 "P.win": "b_windowE", "P.well": "m_grate_A", "P.winold": "b_windowE", "P.web": "m_grate_A", "P.pry": "m_rear_door", "P.latch": "b_cellar_doorB", "P.porch": "s_porch_door",
 "P.heard": "t_master", "P.light": "m_butler",
 "S.clothes": "s_jb_room", "S.burke": "s_burke_room", "S.audio": "m_phone_desk", "S.read": "m_spiral_B",
 "L.text": "m_spiral_B", "L.long": "m_spiral_B", "L.amt": "m_spiral_B", "L.film": "m_spiral_B", "L.south": "m_spiral_B", "L.noprint": "m_spiral_B", "L.house": "m_spiral_B",
}
for k in ["F.cod", "F.skull", "F.order", "F.lig", "F.genital", "F.pine", "F.stun", "F.uw", "F.nail", "F.codis", "F.bode", "F.lacy", "F.multi", "F.retest", "F.clothes"]:
    RAMSEY_PLACE[k] = "b_cellar_A"
HOUSEWIDE = ["P.noforce", "P.locked", "P.layout"]       # whole-house claims start at the house centre but float
RAMSEY_TIME = {  # node -> (t0, t1) in minutes since 25 Dec 1996 00:00
 "O.pad": (WI.NIGHT[0], WI.NIGHT[1]), "O.false": WI.NIGHT, "O.pen": WI.NIGHT, "O.brush": (WI.NIGHT[0], WI.RT(26, 13, 0)), "O.flash": (WI.RT(26, 5, 55), WI.RT(26, 13, 0)),
 "O.bowl": (WI.RT(26, 5, 55), WI.RT(26, 13, 0)), "O.bowlprint": (WI.RT(26, 5, 55), WI.RT(26, 13, 0)),
 "O.cord": (WI.RT(26, 12, 55), WI.RT(26, 13, 5)), "O.tapecord": (WI.RT(26, 12, 55), WI.RT(26, 13, 5)), "O.gown": (WI.RT(26, 12, 55), WI.RT(26, 13, 5)),
 "O.blanket": (WI.RT(26, 12, 55), WI.RT(26, 13, 5)), "O.shoe": (WI.RT(26, 12, 55), WI.RT(26, 13, 5)), "O.palm": (WI.RT(26, 5, 55), WI.RT(26, 13, 5)),
 "O.garland": (WI.RT(26, 5, 55), WI.RT(26, 13, 5)), "O.items": (WI.RT(26, 12, 0), WI.RT(29, 23, 59)), "O.bed": (WI.RT(26, 10, 30), WI.RT(26, 13, 0)),
 "T.last": (WI.RT(25, 22, 0), WI.RT(25, 22, 30)), "T.kid": (WI.RT(26, 5, 55), WI.RT(26, 14, 0)), "T.note": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)),
 "T.noteloc": (WI.RT(26, 5, 55), WI.RT(26, 6, 40)), "T.911": (WI.RT(26, 5, 50), WI.RT(26, 5, 55)), "T.open": (WI.RT(26, 10, 30), WI.RT(26, 13, 0)),
 "T.french": (WI.RT(26, 6, 0), WI.RT(26, 6, 40)), "T.white": (WI.RT(26, 6, 15), WI.RT(26, 7, 28)), "T.j10": (WI.RT(26, 9, 45), WI.RT(26, 10, 15)),
 "T.found": (WI.RT(26, 12, 55), WI.RT(26, 13, 5)), "T.handled": (WI.RT(26, 13, 5), WI.RT(26, 13, 30)), "T.rigor": (WI.RT(26, 13, 0), WI.RT(26, 13, 10)),
 "T.nocall": (WI.RT(26, 8, 0), WI.RT(26, 13, 0)), "T.scream": (WI.RT(26, 0, 0), WI.RT(26, 0, 30)), "T.burke": (WI.RT(26, 6, 0), WI.RT(26, 8, 10)),
 "P.win": (WI.RT(26, 9, 45), WI.RT(26, 10, 15)), "P.well": (WI.RT(26, 9, 45), WI.RT(26, 13, 0)), "P.winold": (WI.RT(26, 0, 0) - 150 * 1440, WI.RT(26, 0, 0) - 120 * 1440),
 "P.web": (WI.RT(26, 9, 45), WI.RT(26, 13, 0)), "P.pry": (WI.RT(29, 0, 0), WI.RT(29, 23, 59)), "P.latch": (WI.RT(26, 6, 0), WI.RT(26, 13, 5)), "P.porch": (WI.RT(26, 5, 55), WI.RT(26, 8, 0)),
 "P.heard": (WI.RT(25, 22, 30), WI.RT(26, 5, 45)), "P.light": (WI.RT(26, 6, 10), WI.RT(26, 6, 20)), "P.noforce": (WI.RT(26, 5, 55), WI.RT(26, 8, 0)), "P.locked": (WI.RT(26, 6, 0), WI.RT(26, 8, 0)),
 "P.layout": (WI.NIGHT[0], WI.RT(26, 13, 0)), "P.keys": (WI.NIGHT[0], WI.NIGHT[1]),
 "S.clothes": (WI.RT(25, 22, 0), WI.RT(25, 22, 30)), "S.pine": WI.NIGHT, "S.burke": (WI.RT(26, 5, 55), WI.RT(26, 6, 40)), "S.audio": (WI.RT(26, 5, 50), WI.RT(26, 5, 55)),
 "S.read": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)), "S.same": WI.NIGHT,
 "L.text": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)), "L.long": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)), "L.amt": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)), "L.film": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)),
 "L.south": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)), "L.noprint": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)), "L.house": (WI.RT(26, 5, 44), WI.RT(26, 5, 46)),
}
for k in ["F.cod", "F.skull", "F.order", "F.lig", "F.genital", "F.pine", "F.stun", "F.clothes"]: RAMSEY_TIME[k] = (WI.RT(26, 13, 0), WI.RT(27, 12, 0))   # found -> autopsy (27 Dec)

def note_text():
    t = open("/workspace/ramsey/wiki.txt").read(); a = t.index("> Mr. Ramsey, Listen carefully!"); b = t.index("S.B.T.C", a) + len("S.B.T.C")
    return t[a + 2:b].replace(" [sic]", "").replace("  ", " ").strip()
def note_sentences(t):
    import re
    p = t.replace("Mr. ", "Mr\x00").replace("$118,000.00", "$118,000\x01")
    parts = re.split(r"(?<=[.!?])\s+", p)
    return [x.replace("\x00", ". ").replace("\x01", ".00").strip() for x in parts if x.strip()]
def build_ramsey():
    sys.path.insert(0, "/workspace/ramsey/oro"); import ramsey_pass as RP
    c = Case(); c.name = "ramsey"; c.mod = RP
    c.ids = list(RP.ALL); c.N = len(c.ids); c.node = dict(RP.NODE)
    c.kind = [RP.NODE[i]["kind"] for i in c.ids]; c.levy_base = np.array([RP.LEVY_BASE[i] for i in c.ids]); c.nov = np.array([RP.NOV[i] for i in c.ids])
    c.corr = np.array([RP.CORR[i] for i in c.ids], float); c.edges = [dict(e) for e in RP.E_ALL]
    c.AGREE = dict(RP.AGREE); c.MESH_AGREE = set(RP.AGREE); c.repair_rule = True      # support 1, mirror 1, same_lever .4
    c.rs = 4.0; c.tau = 30.0; c.zs = 3.0; c.unit_t = "min"; c.unit_s = "m"
    c.anchor = np.full((c.N, 3), np.nan); c.place = {}
    ctr = GR.xyz("m_centroid"); c.float_center = ctr
    for k, i in enumerate(c.ids):
        pl = RAMSEY_PLACE.get(i)
        if pl: c.anchor[k] = GR.xyz(pl); c.place[i] = pl
    c.t0 = np.zeros(c.N); c.t1 = np.zeros(c.N); c.t_basis = {}
    for k, i in enumerate(c.ids):
        if i in RAMSEY_TIME: c.t0[k], c.t1[k] = RAMSEY_TIME[i]; c.t_basis[i] = "event interval"
        else:
            m = (RP.DATE[i] - 1996.98) * 525960.0; c.t0[k] = c.t1[k] = m; c.t_basis[i] = "record date (year fraction of the source)"
    NOTE = note_text(); sents = note_sentences(NOTE); n0 = c.N
    wi_tier = RP.SRC["WI"][1]
    for j, sen in enumerate(sents):
        i = f"N.{j + 1:02d}"; node = dict(id=i, dom="NoteText", kind="clear", text=sen, src=["WI"], lev=[], tier=wi_tier, date=None); c.node[i] = node; c.ids.append(i)
        c.kind.append("clear"); c.levy_base = np.append(c.levy_base, RP.W_LEVY["clear"] * wi_tier / 14.0); c.nov = np.append(c.nov, 0.5); c.corr = np.append(c.corr, 1.0)
        c.edges.append(dict(a="L.text", b=i, type="same_lever", note="note sentence (verbatim public text)"))
        low = sen.lower()
        if "$" in sen or "118" in sen: c.edges.append(dict(a="L.amt", b=i, type="same_lever", note="keyword rule: $ / 118"))
        if "southern" in low: c.edges.append(dict(a="L.south", b=i, type="same_lever", note="keyword rule: southern"))
        if any(w in low for w in ("bank", "brown paper bag", "8 and 10")): c.edges.append(dict(a="L.house", b=i, type="same_lever", note="keyword rule: bank / bag / 8-10 call"))
        c.anchor = np.vstack([c.anchor, GR.xyz("m_spiral_B")]); c.place[i] = "m_spiral_B"
        c.t0 = np.append(c.t0, WI.RT(26, 5, 44)); c.t1 = np.append(c.t1, WI.RT(26, 5, 46)); c.t_basis[i] = "note found about 05:45 (authorship time unknown)"
    c.N = len(c.ids)
    c.text = [None] * n0 + sents; c.synthetic = [False] * c.N; c.note_sentences = sents; c.note_text = NOTE
    c.wires = WI.ramsey_wires()
    c.wire_xyz = lambda place: GR.xyz(place)
    c.overlap_rule = dict(r=3.0, tau=10.0, zs=3.0)           # metres, minutes
    return c

# =========================== PETERSON ===========================
PET = "/workspace/oroboro-research/state_summary/peterson_pass/"
def build_peterson():
    sys.path.insert(0, PET); sys.path.insert(0, R + "Oroboro/research/metastasis-native")
    import nodes_p, edges_p, overlay_p
    from oro_native import load_params
    from pyproj import Transformer
    P = load_params(R + "Oroboro/research/metastasis-native/params.json"); W_LEVY = P["levy_weights"]
    ROLE_KIND = dict(record="colonize", challenge="detach", disposition="clear", party="clear", open="extract", context="clear")   # variant B of the earlier pass
    c = Case(); c.name = "peterson"; c.P = P
    sys.path.insert(0, "/workspace/oroboro-research/peterson_sandbox"); sys.path.insert(0, "/workspace/oroboro-research/metastasis_native")
    import relations as REL
    V4, R4, _t, _d = REL.build()
    N = [dict(v) for v in V4 if v["domain"] != "place"]     # 84 pass nodes + 12 added opinion-quoted variables (v4 sandbox); place variables replaced by coordinates
    c.ids = [n["id"] for n in N]; c.N = len(N); c.node = {n["id"]: n for n in N}
    c.kind = [ROLE_KIND[n["role"]] for n in N]; c.levy_base = np.array([W_LEVY[k] / 14.0 for k in c.kind])
    mt = np.array([datetime.fromisoformat(n["origin"]).timestamp() for n in N]); rank = np.lexsort((np.arange(c.N), mt)).argsort(); c.nov = rank / max(1, c.N - 1)
    c.corr = np.array([len(set(n["src"])) for n in N], float)
    c.edges = [dict(e) for e in edges_p.E]
    keep = set(n["id"] for n in N)
    for r in R4:       # v4 generated relations: shared_object/place/window/source/filing are NEUTRAL (weight 0.2 in v4); stated_* duplicate edges_p and are skipped
        if r["type"].startswith("stated_") or r["a"] not in keep or r["b"] not in keep: continue
        c.edges.append(dict(a=r["a"], b=r["b"], type="neutral", note=r["type"] + ":" + r["basis"]))
    c.AGREE = {"support": 1.0, "same_lever": 0.4, "provenance": 0.4, "neutral": 0.2}; c.MESH_AGREE = {"support"}
    c.repair_rule = False
    c.rs = 2500.0; c.tau = 3.0; c.zs = 1.0; c.unit_t = "day"; c.unit_s = "m"
    topo = json.load(open(PET + "topo/topo_samples.json"))["points"]
    tr = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    mx, my = topo["berkeley_marina"]["utm_e"], topo["berkeley_marina"]["utm_n"]
    PTS = {k: np.array([v["utm_e"] - mx, v["utm_n"] - my, v["cudem_m"]]) for k, v in topo.items()}
    # Modesto: city-level centroid only (37.6391 N, 121.0008 W per public gazetteer); no street address used for anything
    e, n_ = tr.transform(-121.0008, 37.6391); PTS["modesto"] = np.array([e - mx, n_ - my, 27.0])
    c.pts = PTS
    GPLACE = {"G.berkeley_marina": "berkeley_marina", "G.brooks_area": "brooks_centre", "G.laci_recovery": "point_isabel", "G.conner_recovery": "conner_mark",
              "G.cheng_path": "cheng_anchor", "G.feagin_origin": "albany_bulb", "G.warehouse": "modesto", "G.home": "modesto"}
    memb = {}
    for g, (lab, mem, onmap, basis) in overlay_p.G.items():
        for m in mem: memb.setdefault(m, []).append(GPLACE[g])
    c.anchor = np.full((c.N, 3), np.nan); c.place = {}
    for k, i in enumerate(c.ids):
        if i in memb:
            pts = [PTS[p] for p in memb[i]]; c.anchor[k] = np.mean(pts, axis=0); c.place[i] = "+".join(sorted(set(memb[i])))
    XPLACE = {"X.golf_plan": "modesto", "X.dog_1018": "modesto", "X.marina_receipt": "berkeley_marina", "X.jacket_dry": "modesto", "X.home_timing": "modesto",
              "X.washer": "modesto", "X.late_fishing": "modesto", "X.duct_tape": "point_isabel", "X.galloway": "point_isabel"}
    for k, i in enumerate(c.ids):
        if i in XPLACE: c.anchor[k] = PTS[XPLACE[i]]; c.place[i] = XPLACE[i]
    c.float_center = PTS["berkeley_marina"] * 0.0
    D = lambda s: datetime.fromisoformat(s).timestamp() / 86400.0
    EVENT = {"frey", "boat", "tarp", "vehicle", "recovery"}
    ev = {}
    for (s, e_, lab, cat, ids_, src) in overlay_p.EV:
        for i in ids_: ev.setdefault(i, {"event": [], "record": []})["event" if cat in EVENT else "record"].append((D(s), D(e_) + 0.999))
    XT = {"X.golf_plan": ("2002-12-23", 0.0, 1.0), "X.dec23_call": ("2002-12-23", 0.75, 1.0), "X.dog_1018": ("2002-12-24", 10 / 24 + 17 / 1440, 10 / 24 + 19 / 1440),
          "X.marina_receipt": ("2002-12-24", 12 / 24 + 53.5 / 1440, 12 / 24 + 54.5 / 1440), "X.jacket_dry": ("2002-12-24", 0.6, 0.9), "X.cell_messages": ("2002-12-24", 0.54, 0.72),
          "X.home_timing": ("2002-12-24", 16 / 24 + 5 / 1440, 17 / 24 + 30 / 1440), "X.washer": ("2002-12-24", 0.7, 1.0), "X.late_fishing": ("2002-12-24", 0.7, 1.0),
          "X.frey_met": ("2002-11-20", 0.0, 1.0), "X.duct_tape": ("2003-04-14", 0.0, 1.0), "X.galloway": ("2004-03-01", 0.0, 0.999)}
    c.t0 = np.zeros(c.N); c.t1 = np.zeros(c.N); c.t_basis = {}
    for k, i in enumerate(c.ids):
        if i in XT:
            d0 = D(XT[i][0]); c.t0[k] = d0 + XT[i][1]; c.t1[k] = d0 + XT[i][2]; c.t_basis[i] = "time stated in the opinion (hour as given, otherwise a day part)"; continue
        e = ev.get(i)
        if e and e["event"]: lst = e["event"]; b = "dated event"
        elif e and e["record"]: lst = e["record"]; b = "dated record event (trial/filing/ruling)"
        else: d = D(c.node[i]["origin"]); lst = [(d, d + 0.999)]; b = "date entered the record"
        c.t0[k] = min(x[0] for x in lst); c.t1[k] = max(x[1] for x in lst); c.t_basis[i] = b
    c.text = [ (c.node[i].get("quote") or None) for i in c.ids]; c.synthetic = [False] * c.N
    c.wires = WI.peterson_wires(PTS)
    c.wire_xyz = lambda place: PTS[place]
    c.overlap_rule = dict(r=2500.0, tau=1.0, zs=1.0)         # metres, days
    return c
