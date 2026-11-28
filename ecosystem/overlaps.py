"""Space/time overlaps between wires (player-trace waypoints). Rule (stated, configurable):
   two waypoints from DIFFERENT tracks overlap if  d(space; z weighted by zs) <= r   AND   gap(interval distance) <= tau.
Ramsey defaults r = 3 m (room scale, schematic), tau = 10 min, zs = 3 (one floor = 9 m effective);  Peterson r = 2.5 km, tau = 1 day.
precision = width of the BROADER of the two time intervals (a narrow precision means a tight overlap; a wide one is a coarse window).
'Unlinked' = no typed edge between the waypoints' evidence nodes in the data AND not the same record AND not in the same sequential-pass cluster."""
import numpy as np
def run(case, r=None, tau=None, seq_labels=None, co=None, ids_index=None, zs=None):
    rule = case.overlap_rule; r = r or rule["r"]; tau = tau or rule["tau"]; zs = zs or rule["zs"]
    W = case.wires; typed = set()
    for e in case.edges:
        if e["type"] != "neutral": typed.add(frozenset((e["a"], e["b"])))
    out = []
    for i in range(len(W)):
        for j in range(i + 1, len(W)):
            a, b = W[i], W[j]
            if a["track"] == b["track"]: continue
            pa, pb = case.wire_xyz(a["place"]), case.wire_xyz(b["place"]); d = float(np.linalg.norm((pa - pb) * np.array([1, 1, zs])))
            gap = max(0.0, max(a["t0"], b["t0"]) - min(a["t1"], b["t1"]))
            if d <= r and gap <= tau:
                A, B = set(a["nodes"]), set(b["nodes"]); same = bool(A & B)
                linked = any(frozenset((x, y)) in typed for x in A for y in B)
                sq = False
                if seq_labels: sq = any(seq_labels.get(x) is not None and seq_labels.get(x) == seq_labels.get(y) for x in A for y in B if x != y)
                cot = None
                if co is not None and ids_index is not None:
                    vals = [co[ids_index[x], ids_index[y]] for x in A for y in B if x != y and x in ids_index and y in ids_index]; cot = float(max(vals)) if vals else None
                out.append(dict(a=a["track"], b=b["track"], place_a=a["place"], place_b=b["place"], d=d, gap=float(gap), precision=float(max(a["t1"] - a["t0"], b["t1"] - b["t0"])),
                                t0=float(max(a["t0"], b["t0"])), flag=f'{a["flag"]}/{b["flag"]}', nodes_a=a["nodes"], nodes_b=b["nodes"], note_a=a["note"], note_b=b["note"],
                                same_record=same, typed_link=linked, same_seq_cluster=sq, tank_co=cot, unlinked=(not same and not linked and not sq)))
    return out
def same_place(case, r=None, zs=None, min_gap=None):
    """Same place (within r), ANY time gap: lists pairs of waypoints from different tracks sorted by gap (the 'same place, different time' view)."""
    rule = case.overlap_rule; r = r or rule["r"]; zs = zs or rule["zs"]; W = case.wires; out = []
    for i in range(len(W)):
        for j in range(i + 1, len(W)):
            a, b = W[i], W[j]
            if a["track"] == b["track"] or a["place"] != b["place"] and np.linalg.norm((case.wire_xyz(a["place"]) - case.wire_xyz(b["place"])) * np.array([1, 1, zs])) > r: continue
            gap = max(0.0, max(a["t0"], b["t0"]) - min(a["t1"], b["t1"]))
            out.append(dict(a=a["track"], b=b["track"], place=a["place"], gap=float(gap), na=a["note"], nb=b["note"]))
    return sorted(out, key=lambda x: x["gap"])
def sweep(case, factors=(0.5, 1, 2), **kw):
    rule = case.overlap_rule; res = {}
    for fr in factors:
        for ft in factors: res[(fr, ft)] = len(run(case, r=rule["r"] * fr, tau=rule["tau"] * ft, **kw))
    return res
