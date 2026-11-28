import sys; sys.path.insert(0,'/workspace/oroboro-research/state_summary/peterson_pass'); sys.path.insert(0,'/workspace/oroboro-research/state_summary/peterson_pass/sources')
from nodes_p import N; from prep_text import norm
cache={}; bad=[]; ok=0
for x in N:
    if not x["qfile"]: continue
    t=cache.setdefault(x["qfile"], norm(open(x["qfile"],encoding="utf-8",errors="ignore").read()))
    if norm(x["quote"]) in t: ok+=1
    else: bad.append(x["id"])
print("nodes",len(N),"quotes ok",ok,"not found",bad)
