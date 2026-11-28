"""Observable predicates DECLARED BEFORE ANY RUN (file written before run_all.py was executed).
A view = dict(active:set, gate:{id:int}, label:{id:str}, resolved:{'a|b':[clear ids]}, edges:set of (a,b,type) present)"""
def admitted(v, i): return i in v["active"] and v["gate"].get(i, 0) > 0
def same(v, *ids): return all(admitted(v, i) for i in ids) and len({v["label"][i] for i in ids}) == 1
def unresolved(v, a, b): return (a in v["active"] and b in v["active"]) and (f"{a}|{b}" not in v["resolved"])
def resolved_by(v, a, b, c): return c in v["resolved"].get(f"{a}|{b}", [])
OPS = [
 ("OP1","Timeline spine holds: T.last~T.note in one cluster and T.911~T.found in one cluster", lambda v: same(v,"T.last","T.note") and same(v,"T.911","T.found")),
 ("OP2","Injury set coheres: F.cod, F.skull, F.lig, F.genital in one cluster", lambda v: same(v,"F.cod","F.skull","F.lig","F.genital")),
 ("OP3","Ligature provenance conflict (O.tapecord vs O.brush) is present and unresolved", lambda v: unresolved(v,"O.tapecord","O.brush")),
 ("OP4","Note-authorship conflict (L.six vs L.cbi) is present and unresolved", lambda v: unresolved(v,"L.six","L.cbi")),
 ("OP5","DNA conflicts (F.bode vs F.lacy; F.lacy vs F.multi) are present and unresolved", lambda v: unresolved(v,"F.bode","F.lacy") and unresolved(v,"F.lacy","F.multi")),
 ("OP6","Access conflict (P.noforce vs P.well) is present and unresolved", lambda v: unresolved(v,"P.noforce","P.well")),
 ("OP7","Statement-vs-record conflicts (S.pine vs F.pine; S.clothes vs F.clothes) are present and unresolved", lambda v: unresolved(v,"S.pine","F.pine") and unresolved(v,"S.clothes","F.clothes")),
 ("OP8","Legal-standards rule: J.wolf vs J.gj resolved by C.std, while J.lacy vs J.later stays unresolved", lambda v: resolved_by(v,"J.wolf","J.gj","C.std") and unresolved(v,"J.lacy","J.later")),
 ("OP9","Kidnap frame is not admitted (T.kid recycled)", lambda v: "T.kid" in v["active"] and v["gate"].get("T.kid",0)==0),
 ("OP10","Cellar-room check cluster: T.french, T.white, P.latch in one cluster", lambda v: same(v,"T.french","T.white","P.latch")),
]
