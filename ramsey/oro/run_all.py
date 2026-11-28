import sys, json, math, collections
sys.path.insert(0,'/workspace/ramsey/oro')
import numpy as np
import ramsey_pass as R
from predicates import OPS
from nodes import N, SRC
ALL=R.ALL; NODE=R.NODE; out={}
def view_from(res, extra_resolved=None):
    return dict(active=set(res["ids"]), gate={k:g for k,g in zip(res["ids"],res["gate"])}, label=dict(zip(res["ids"],res["labels"])), resolved=res["resolved"])
# ---------- whole pass (L0) + determinism check ----------
W=R.run_pipeline(ALL,label="W"); W2=R.run_pipeline(ALL,label="W2")
out["deterministic"]=(W["gate"]==W2["gate"] and W["labels"]==W2["labels"] and W["w"]==W2["w"])
out["W"]=W
ids=W["ids"]; base=np.array([R.LEVY_BASE[i] for i in ids]); base=base/base.sum(); ratio=dict(zip(ids,np.array(W["w"])/base))
# ---------- PIP loop (Caitlyn's sandbox extension) ----------
unres=set()
for x in R.E_ALL:
    if x["type"]=="contradict" and f'{x["a"]}|{x["b"]}' not in W["resolved"]: unres|={x["a"],x["b"]}
rec=[k for k,l in zip(ids,W["labels"]) if l=="_recycled"]
entr={}
for k in rec: entr.setdefault(k,[]).append("Oasis recycle")
for k in W["unattached"]: entr.setdefault(k,[]).append("unattached (no admitted neighbour cluster of size>=3)")
for k in sorted(unres):
    if NODE[k]["kind"] in ("extract","fail") and W["gate"][ids.index(k)]>0: entr.setdefault(k,[]).append("open node (extract/fail kind on an unresolved contradiction)")
for k in ids:
    if W["gate"][ids.index(k)]>0 and ratio[k]<0.6 and k not in entr: entr.setdefault(k,[]).append("high drift (final weight < 0.6 of registered base share)")
pip=set(entr); loops=[]; entered_log=[dict(loop=0,entered={k:entr[k] for k in sorted(entr)})]
def congeal(pipset):
    ps=sorted(pipset); par={i:i for i in ps}
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for x in R.E_ALL:
        if x["type"] in R.AGREE and x["a"] in pipset and x["b"] in pipset: par[f(x["a"])]=f(x["b"])
    comp={}
    for i in ps: comp.setdefault(f(i),[]).append(i)
    return [sorted(c) for c in comp.values()]
main=set(ALL)-pip
for loop in range(1,7):
    # Genesis loop: main re-seeded without the pip contents
    rm=R.run_pipeline(sorted(main),label=f"main{loop}")
    mini=congeal(pip)
    congealed=[c for c in mini if len(c)>=2]; singles=[c[0] for c in mini if len(c)==1]
    # new entrants from main run (only Oasis recycle / unattached)
    newent={}
    for k,l in zip(rm["ids"],rm["labels"]):
        if l=="_recycled": newent.setdefault(k,["Oasis recycle (in loop %d main)"%loop])
    for k in rm["unattached"]: newent.setdefault(k,["unattached (loop %d main)"%loop])
    # re-emergence trial
    cand=[k for c in congealed for k in c]; bonus={k:len(c)-1 for c in congealed for k in c}
    rt=R.run_pipeline(sorted(main|set(cand)),corr_bonus=bonus,label=f"reentry{loop}")
    cl=R.cluster_table(rt); size={c:len(m) for c,m in cl.items()}
    gi={k:g for k,g in zip(rt["ids"],rt["gate"])}; lb=dict(zip(rt["ids"],rt["labels"]))
    reem={}
    for k in cand:
        if gi[k]>0 and k not in rt["unattached"] and lb[k]!="_recycled" and size.get(lb[k],0)>=3:
            mem=[m for m in cl[lb[k]] if m not in pip]
            nbr=sorted({(x["b"] if x["a"]==k else x["a"]) for x in R.E_ALL if k in (x["a"],x["b"]) and (x["b"] if x["a"]==k else x["a"]) in main and x["type"] in R.AGREE})
            reem[k]=dict(cluster=lb[k],cluster_size=size[lb[k]],cluster_main_members=mem,agree_neighbours_in_main=nbr)
    prev=set(pip)
    pip=(pip-set(reem))|set(newent)
    main=set(ALL)-pip
    loops.append(dict(loop=loop,main_n=len(rm["ids"]),main_clusters=len(R.cluster_table(rm)),main_frust=len(rm["frust"]),
        pip_in=sorted(prev),mini=[c for c in mini],congealed=congealed,singletons=sorted(singles),new_entrants={k:newent[k] for k in sorted(newent)},
        candidates=sorted(cand),reemerged={k:reem[k] for k in sorted(reem)},pip_out=sorted(pip),
        reentry_unattached=rt["unattached"],reentry_frust=len(rt["frust"])))
    if pip==prev: break
out["pip_loops"]=loops; out["pip_entered0"]=entered_log
out["pip_final"]=sorted(pip)
F=R.run_pipeline(sorted(main),label="final_main"); out["final_main"]=F
out["census"]=dict(main=len(main),pip=len(pip),total=len(main)+len(pip),ok=(len(main)+len(pip)==len(ALL) and not (main&pip)))
out["final_congeal"]=congeal(pip)
# ---------- decomposition D, recombination R, equivalence ----------
doms=sorted({n["dom"] for n in N}); D={}; Dview=dict(active=set(),gate={},label={},resolved={}); Wsh={}
tot_base=sum(R.LEVY_BASE[i] for i in ALL)
for d in doms:
    mem=[n["id"] for n in N if n["dom"]==d]; rd=R.run_pipeline(mem,label="D_"+d); D[d]=rd
    share=sum(R.LEVY_BASE[i] for i in mem)/tot_base
    for k,g,l in zip(rd["ids"],rd["gate"],rd["labels"]):
        Dview["active"].add(k); Dview["gate"][k]=g; Dview["label"][k]=(d+":"+l if l!="_recycled" else l)
    Dview["resolved"].update(rd["resolved"])
    Wsh[d]=dict(members=mem,share=share,w_mass=sum(W["w"][ids.index(k)] for k in mem),
                d_mass=share*sum(rd["w"]),gate_mismatch=sum(1 for k,g in zip(rd["ids"],rd["gate"]) if (g>0)!=(W["gate"][ids.index(k)]>0)))
# Recombination: whole edge set restored; resolution rule + mesh consensus on whole graph; one label-propagation pass with part weights
wD=np.zeros(len(ALL))
for d in doms:
    for k,wv in zip(D[d]["ids"],D[d]["w"]): wD[ALL.index(k)]=wv*Wsh[d]["share"]
ix={k:i for i,k in enumerate(ALL)}; adm=np.array([Dview["gate"][k]>0 for k in ALL])
nl=[Dview["label"][k] for k in ALL]
# relabel each admitted node by a fresh id and propagate over ALL agree edges (cross-domain edges now present)
nl=[k if adm[i] else "_recycled" for i,k in enumerate(ALL)]
Am=np.zeros((len(ALL),)*2)
for x in R.E_ALL:
    if x["type"] in R.AGREE: a,b=ix[x["a"]],ix[x["b"]]; Am[a,b]=Am[b,a]=max(Am[a,b],R.AGREE[x["type"]])
order=sorted(range(len(ALL)),key=lambda i:(-wD[i],ALL[i]))
# start from part labels (domain-local clusters) so that recombination merges parts rather than re-gating
nl=[Dview["label"][k] if adm[i] else "_recycled" for i,k in enumerate(ALL)]
for _ in range(60):
    ch=False
    for i in order:
        if not adm[i]: continue
        sc={nl[i]:wD[i]}
        for j in np.where(Am[i]>0)[0]:
            if adm[j]: sc[nl[j]]=sc.get(nl[j],0)+Am[i,j]*wD[j]
        best=max(sc.items(),key=lambda kv:(kv[1],kv[0]))[0]
        if best!=nl[i]: nl[i]=best; ch=True
    if not ch: break
Rview=dict(active=set(ALL),gate={k:Dview["gate"][k] for k in ALL},label=dict(zip(ALL,nl)),resolved=W["resolved"])  # resolution rule evaluated on the whole edge set
Wview=view_from(W)
# per-part delta reconciliation through the real relay: whole masses vs local (decomposed) masses, repeated ticks to show damping
rl=R.Relay(len(ALL)); ticks=[]
reg={d:{"flights":int(round(1e5*Wsh[d]["w_mass"])),"status":"ok"} for d in doms}
loc={d:{"flights":int(round(1e5*Wsh[d]["d_mass"])),"status":"ok" if Wsh[d]["gate_mismatch"]==0 else "degraded"} for d in doms}
deltas={d:abs(loc[d]["flights"]-reg[d]["flights"])/max(1,reg[d]["flights"])+(0.1 if loc[d]["status"]!=reg[d]["status"] else 0) for d in doms}
radio_pool=[NODE[k]["text"] for k in ALL if Dview["gate"][k]>0]
for t in range(6):
    o=rl.tick({"register":reg,"radio":radio_pool,"local":loc}); ticks.append(dict(tick=o["tick"],pulse=o["pulse"],pressure=o["pressure"],limit=o["limit"],coherent=o["coherent"],isolated=o["isolated"],total=o["observable"]["totalFlights"]))
    # isolated part is re-registered as ok by the driver on next tick (documented behaviour)
rl.close()
out["decomp"]=dict(domains=doms,Wsh=Wsh,deltas=deltas,reg=reg,loc=loc,relay_ticks=ticks,
    D_summary={d:dict(n=len(D[d]["ids"]),iters=D[d]["iterations"],clusters=len(R.cluster_table(D[d])),frust=len(D[d]["frust"]),committed=sum(1 for g in D[d]["gate"] if g==2),recycled=sum(1 for g in D[d]["gate"] if g==0)) for d in doms})
eq=[]
for oid,desc,fn in OPS:
    w=bool(fn(Wview)); d=bool(fn(Dview)); r=bool(fn(Rview)); eq.append(dict(id=oid,desc=desc,W=w,D=d,R=r,match_RW=(r==w),match_DW=(d==w)))
out["equiv"]=eq
out["Rlabels_clusters"]={}
for k,l in zip(ALL,nl):
    if l!="_recycled": out["Rlabels_clusters"].setdefault(l,[]).append(k)
# ---------- accommodation coding (applied after the run; qualitative; ADAPTATION) ----------
CODE={ # id:(H1,H2,H3,reason)
"O.pad":("A","S","S","house paper and pen are expected if household-origin; an outside actor needs time and access inside the house"),
"O.pen":("A","S","S","house pen replaced by the phone: same logic as O.pad"),
"O.false":("A","S","S","abandoned first start on house pad: same logic as O.pad"),
"O.brush":("A","S","S","handle from a basement paint tote; an outside actor needs prior knowledge of the house or to roam the basement"),
"O.tapecord":("S","A","S","tape and cord not sourced to the house: expected if brought in; household class needs an unseen supply"),
"O.bed":("S","A","A","cord-type fibres on her bed per civil record: easier if materials entered upstairs from outside; household class needs the same cord handled upstairs"),
"O.items":("S","A","A","unowned items in and outside the house per civil record: ownership unresolved"),
"O.shoe":("S","A","A","unmatched, undated shoeprint: could pre-date the event"),
"O.palm":("S","A","A","unmatched palm print on the cellar door: could be innocent and undated"),
"O.blanket":("S","A","A","unidentified hair on the blanket: transfer path unknown"),
"O.bowl":("A","S","S","bowl and spoon out with fruit in the digestive tract: an outside actor needs a reason to serve food; household class fits the parents' non-recollection being an error or omission"),
"F.pine":("A","S","S","fruit eaten some hours before death while parents recall none"),
"F.genital":("S","A","A","assault injury reported as accepted by both parties in the civil record; household classes need a separate mechanism"),
"F.stun":("S","A","A","single retained-pathologist reading; coroner names no instrument; disputed"),
"F.uw":("S","A","A","unknown male material in underwear stain: could be contamination or unrelated deposit"),
"F.nail":("S","A","A","unknown male material under the nails: same"),
"F.codis":("S","A","A","10-marker profile with no database match: same"),
"F.bode":("S","A","A","waistband mixture excluding family on one side; other side unresolved for two members"),
"F.multi":("A","S","A","expert review says at least two other contributors and no timing: weakens a single-perpetrator reading"),
"F.lacy":("S","X","A","DA letter calls the profile the perpetrator's; household class conflicts with it, noting its DNA premise is disputed"),
"J.lacy":("S","X","A","2008 exclusion of the family as suspects; a statement of the DA's position, not a court finding"),
"J.gj":("X","S","S","true bills on the parents (not prosecuted, standard is probable cause, 4 of 18 pages public): an intruder-only class conflicts"),
"J.wolf":("S","X","A","civil ruling cited as finding intruder evidence more consistent; civil standard; copy truncated"),
"T.nocall":("A","S","S","no ransom contact: external ransom plan expected one; abort or interruption needs an auxiliary assumption"),
"L.south":("S","A","A","dialect line fits neither parent's origin: household class needs it as disguise"),
"L.know":("A","S","S","personal knowledge of house and schedule: external actor needs prior acquaintance or surveillance"),
"L.amt":("A","S","S","ransom figure close to a known bonus: outside actor needs that knowledge"),
"L.six":("S","A","A","six examiners: mother probably did not write it; none identified her"),
"L.cbi":("X","S","S","CBI 'indications' for the mother with incomplete exemplars: strains an intruder-only class"),
"L.noprint":("A","S","S","no unexplained prints on note: outside actor needs gloves or wiping"),
"P.noforce":("A","S","S","no obvious forced entry at first check: outside actor needs an unobserved or non-forced way in"),
"P.keys":("A","S","S","few key-holders: outside actor needs a key, an unlocked door or another entry"),
"P.win":("S","A","A","broken, open window with suitcase: household classes need it to be old or unrelated"),
"P.well":("S","A","A","undisputed window-well disturbance in civil record: household classes need it to be old or unrelated"),
"P.winold":("A","S","S","an earlier break explains the window: outside class needs the break to be recent anyway"),
"P.pry":("S","A","A","apparent less-weathered pry mark at kitchen door jamb (secondary source)"),
"P.light":("S","A","A","basement lights on and butler door ajar: also compatible with family activity"),
"S.clothes":("A","A","A","clothing mismatch: every class needs an auxiliary (re-dressing or recall error)"),
"S.burke":("O","O","O","record does not discriminate"),
}
def tally(excl=None):
    res={}
    for h,col in (("H1",0),("H2",1),("H3",2)):
        s=collections.defaultdict(float)
        for k,v in CODE.items():
            if excl and NODE[k]["dom"]==excl: continue
            s[v[col]]+=R.LEVY_BASE[k]
        tot=sum(s.values()); coded=s["S"]+s["A"]+s["X"]
        res[h]=dict(S=s["S"]/tot,A=s["A"]/tot,X=s["X"]/tot,O=s["O"]/tot,strain=(s["X"]/coded if coded else 0),support=(s["S"]/coded if coded else 0))
    return res
cnt={h:dict(collections.Counter(v[c] for v in CODE.values())) for h,c in (("H1",0),("H2",1),("H3",2))}
out["class_code"]=dict(codes={k:dict(H1=v[0],H2=v[1],H3=v[2],why=v[3],dom=NODE[k]["dom"],levy=R.LEVY_BASE[k]) for k,v in CODE.items()},tally=tally(),counts=cnt,
    loo={d:tally(d) for d in sorted({NODE[k]["dom"] for k in CODE})})
json.dump(out,open('/workspace/ramsey/oro/result.json','w'),indent=1,default=lambda o: o if not isinstance(o,(np.floating,np.integer)) else o.item())
print("done")
