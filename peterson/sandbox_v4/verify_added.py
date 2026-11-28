import sys; sys.path.insert(0,'/workspace/oroboro-research/state_summary/peterson_pass/sources'); sys.path.insert(0,'.')
from prep_text import norm; from added_nodes import N
t=norm(open(N[0]["qfile"],encoding="utf-8",errors="ignore").read())
print({x["id"]: norm(x["quote"]) in t for x in N})
