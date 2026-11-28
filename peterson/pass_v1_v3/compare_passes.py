import json, numpy as np
H="/workspace/oroboro-research/state_summary/peterson_pass/"
p1=json.load(open(H+"peterson_pass_result.json"))["A_primary"]; P2=json.load(open(H+"peterson_pass2_result.json"))
out={}
def cmp(p2name):
    p2=P2[p2name]; a={n["id"]:n for n in p1["nodes"]}; b={n["id"]:n for n in p2["nodes"]}
    ids=list(a); s1=sum(a[i]["levy_w"] for i in ids); s2=sum(b[i]["levy_w"] for i in ids)
    gate_changes=[dict(id=i,p1=a[i]["gate"],p2=b[i]["gate"]) for i in ids if a[i]["gate"]!=b[i]["gate"]]
    sh=[(i,a[i]["levy_w"]/s1,b[i]["levy_w"]/s2) for i in ids]
    mov=sorted(sh,key=lambda t:-abs(t[2]/t[1]-1))
    r1={i:k for k,i in enumerate(sorted(ids,key=lambda i:-a[i]["levy_w"]))}; r2={i:k for k,i in enumerate(sorted(ids,key=lambda i:-b[i]["levy_w"]))}
    from math import isfinite
    rho=float(np.corrcoef([r1[i] for i in ids],[r2[i] for i in ids])[0,1])
    f1={(f["a"],f["b"]) for f in p1["mesh"]["frustrated"]}; f2={(f["a"],f["b"]) for f in p2["mesh"]["frustrated"]}
    ov=[dict(id=n["id"],gate=n["gate"],share=n["levy_w"]) for n in p2["nodes"] if n["id"].startswith(("G.","TL."))]
    return dict(p2=p2name,iters=(p1["iterations"],p2["iterations"]),status=(p1["status"],p2["status"]),
      gates=(dict(commit=sum(1 for n in a.values() if n["gate"]=="commit"),buffer=sum(1 for n in a.values() if n["gate"]=="buffer"),recycle=sum(1 for n in a.values() if n["gate"]=="recycle")),
             dict(commit=sum(1 for n in b.values() if n["gate"]=="commit"),buffer=sum(1 for n in b.values() if n["gate"]=="buffer"),recycle=sum(1 for n in b.values() if n["gate"]=="recycle"))),
      gate_changes_original_nodes=gate_changes, n_gate_changes=len(gate_changes),
      frustrated_p1=sorted(f1), frustrated_p2=sorted(f2), new_frustrated=sorted(f2-f1), resolved_frustrated=sorted(f1-f2),
      mesh=(p1["mesh"]["mesh_nodes"],p1["mesh"]["mesh_edges"],p2["mesh"]["mesh_nodes"],p2["mesh"]["mesh_edges"]), genesis_components=(p1["mesh"]["components_seeded_by_genesis"],p2["mesh"]["components_seeded_by_genesis"]),
      levy_total=(p1["levy"]["total_weight"],p2["levy"]["total_weight"]), sponge=(p1["sponge"],p2["sponge"]),
      n_clusters=(len(p1["clusters"]),len(p2["clusters"])), top_cluster=(p1["clusters"][0]["hub"],round(p1["clusters"][0]["share"],3),p2["clusters"][0]["hub"],round(p2["clusters"][0]["share"],3)),
      rank_corr=rho, top_movers=[dict(id=i,share1=round(x,4),share2=round(y,4),ratio=round(y/x,2)) for i,x,y in mov[:10]],
      pg=(p1["principles_gate"]["score_modifications_total"],p2["principles_gate"]["score_modifications_total"],p1["principles_gate"]["vetoes_total"],p2["principles_gate"]["vetoes_total"]),
      transcriber=(p1["transcriber"]["chronicles"],p2["transcriber"]["chronicles"]), contradictions=(len(p1["delta_reconciliation"]["contradictions"]),len(p2["delta_reconciliation"]["contradictions"])),
      edge_types=p2["edge_types"], overlay_nodes=ov)
for k in P2: out[k]=cmp(k)
json.dump(out,open(H+"pass_comparison.json","w"),indent=1)
for k,v in out.items():
    print(k,{x:v[x] for x in ("iters","status","gates","n_gate_changes","new_frustrated","resolved_frustrated","mesh","genesis_components","levy_total","n_clusters","top_cluster","rank_corr","pg","transcriber","contradictions")})
    print(" gate changes:",[(g["id"],g["p1"],g["p2"]) for g in v["gate_changes_original_nodes"]][:40])
    print(" movers:",v["top_movers"][:5]); print(" overlay:",[(o["id"],o["gate"]) for o in v["overlay_nodes"]])
