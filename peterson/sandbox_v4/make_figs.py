import json, numpy as np, networkx as nx, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sandbox import V0, R0
AN = json.load(open("sandbox_analysis.json")); D = json.load(open("sandbox_runs.json")); ids = AN["ids"]; idx = {k: i for i, k in enumerate(ids)}
core_of = {}
for c in AN["clusters"]:
    for m in c["members"]: core_of[m] = c["core"]
cols = plt.cm.tab10(np.arange(10))
pt = {}
for r in R0: pt.setdefault(tuple(sorted((r["a"], r["b"]))), set()).add(r["type"])
G = nx.Graph(); G.add_nodes_from(ids)
for (a, b), ty in pt.items():
    wgt = 1.0 * ("stated_support" in ty) + 0.2 * len(ty - {"stated_support", "stated_contradict"})
    if wgt > 0: G.add_edge(a, b, weight=wgt)
groups = [c["members"] for c in AN["clusters"]] + [AN["singletons"]]
pos = {}; R = 6.0
for gi, mem in enumerate(groups):
    ang = 2 * np.pi * gi / len(groups); cx, cy = R * np.cos(ang), R * np.sin(ang)
    sub = G.subgraph(mem); pp = nx.spring_layout(sub, seed=7, k=1.1, iterations=200) if len(mem) > 1 else {mem[0]: np.zeros(2)}
    sc = 0.55 + 0.42 * np.sqrt(len(mem))
    for n_, xy in pp.items(): pos[n_] = np.array([cx, cy]) + sc * np.asarray(xy)
frc = AN["locks"]["contradict_sometimes_frustrated"]
fig, ax = plt.subplots(figsize=(19, 11))
neutral = [(a, b) for (a, b), ty in pt.items() if not ty & {"stated_support", "stated_contradict"}]
nx.draw_networkx_edges(G, pos, edgelist=neutral, width=0.25, alpha=0.18, edge_color="#777", ax=ax)
sup = [(a, b) for (a, b), ty in pt.items() if "stated_support" in ty]
nx.draw_networkx_edges(G, pos, edgelist=sup, width=1.6, edge_color="#2e7d32", ax=ax)
con_l = [(a, b) for (a, b), ty in pt.items() if "stated_contradict" in ty and "~".join(sorted((a, b))) not in frc]
con_f = [(a, b) for (a, b), ty in pt.items() if "stated_contradict" in ty and "~".join(sorted((a, b))) in frc]
H = nx.Graph(); H.add_nodes_from(ids); H.add_edges_from(con_l + con_f)
nx.draw_networkx_edges(H, pos, edgelist=con_l, width=2.0, style="dashed", edge_color="#1565c0", ax=ax)
nx.draw_networkx_edges(H, pos, edgelist=con_f, width=2.6, edge_color="#d32f2f", ax=ax)
nc = [cols[core_of[i] % 10] if i in core_of else (0.75, 0.75, 0.75, 1) for i in ids]
ns = [260 if i.startswith("G.") else 120 for i in ids]
nx.draw_networkx_nodes(G, pos, node_color=nc, node_size=ns, edgecolors="k", linewidths=0.4, ax=ax)
nx.draw_networkx_labels(G, pos, labels={i: i for i in ids}, font_size=6.2, ax=ax)
from matplotlib.lines import Line2D
h = [Line2D([0], [0], marker="o", color="w", markerfacecolor=cols[c["core"] % 10], markersize=9, label=f"cluster {c['core']}: {c['tokens']} ({c['size']})") for c in AN["clusters"]]
h += [Line2D([0], [0], marker="o", color="w", markerfacecolor=(0.75, 0.75, 0.75), markersize=9, label="unattached (no 90% partner)"),
      Line2D([0], [0], color="#777", lw=1, alpha=0.5, label="shared object / place / window / source / filing"), Line2D([0], [0], color="#2e7d32", lw=2, label="stated support"),
      Line2D([0], [0], color="#1565c0", lw=2, ls="--", label="stated contradiction, LOCKED (opposite charge) in all runs"), Line2D([0], [0], color="#d32f2f", lw=2.6, label="stated contradiction, FRUSTRATED (odd loop)")]
ax.legend(handles=h, loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=8, frameon=True); ax.set_axis_off()
ax.set_title("Sandbox mesh: 102 public variables, emergent clusters (co-clustered in >=90% of 30 main runs), NaCl locks and frustrated edges", fontsize=11)
plt.tight_layout(); plt.savefig("figs/fig1_cluster_mesh.png", dpi=170); plt.close()
# fig2 co-clustering heatmap
C = np.array(AN["cocluster"]); order = [idx[m] for c in AN["clusters"] for m in c["members"]] + [idx[s] for s in AN["singletons"]]
fig, ax = plt.subplots(figsize=(10, 9)); im = ax.imshow(C[np.ix_(order, order)], cmap="magma", vmin=0, vmax=1)
ax.set_xticks(range(len(order))); ax.set_yticks(range(len(order))); ax.set_xticklabels([ids[i] for i in order], rotation=90, fontsize=4.2); ax.set_yticklabels([ids[i] for i in order], fontsize=4.2)
plt.colorbar(im, ax=ax, fraction=0.04, label="fraction of 30 main runs in the same cluster"); ax.set_title("What sticks together: co-clustering across seeds and warm/cold starts", fontsize=10)
plt.tight_layout(); plt.savefig("figs/fig2_cocluster.png", dpi=170); plt.close()
# fig3 dispute knots, faces
kn = [k for k in AN["knots"] if k["n_contradict"] > 0]
fig, axes = plt.subplots(1, 3, figsize=(16, 6.2), gridspec_kw=dict(width_ratios=[1.2, 1.2, 0.8]))
for ax, k, title in zip(axes, kn[:2] + [None], ["knot K1", "knot K2", "knots K3-K7"]):
    if k is None:
        ks = kn[2:]; Gk = nx.Graph(); fa = set()
        for kk in ks:
            fa |= set(kk["face_plus"])
            for a in kk["members"]: Gk.add_node(a)
    else:
        ks = [k]; Gk = nx.Graph(); Gk.add_nodes_from(k["members"]); fa = set(k["face_plus"])
    mem = set(n for n in Gk.nodes)
    es_s = [(a, b) for (a, b), ty in pt.items() if a in mem and b in mem and "stated_support" in ty]
    es_c = [(a, b) for (a, b), ty in pt.items() if a in mem and b in mem and "stated_contradict" in ty]
    Gk.add_edges_from(es_s + es_c); p = nx.spring_layout(Gk, seed=3, k=0.9)
    fr = set()
    for kk in ks:
        for a, b, kind in kk["frustrated"]:
            aa = a.replace("m:", "").split("~"); bb = b.replace("m:", "").split("~"); fr.add(tuple(sorted(set(aa + bb))) if len(set(aa + bb)) == 2 else None)
    nx.draw_networkx_edges(Gk, p, edgelist=es_s, edge_color=["#d32f2f" if tuple(sorted(e)) in fr else "#2e7d32" for e in es_s], width=2, ax=ax)
    nx.draw_networkx_edges(Gk, p, edgelist=es_c, edge_color=["#d32f2f" if tuple(sorted(e)) in fr else "#1565c0" for e in es_c], style="dashed", width=2, ax=ax)
    nx.draw_networkx_nodes(Gk, p, node_color=["#ffcc80" if n in fa else "#b39ddb" for n in Gk.nodes], node_size=180, edgecolors="k", ax=ax)
    nx.draw_networkx_labels(Gk, p, font_size=6.5, ax=ax); ax.set_axis_off(); ax.set_title(title + (" (frustrated: no consistent 2-face split)" if any(not kk["balanced"] for kk in ks) else " (balanced: two faces)"), fontsize=9)
fig.suptitle("Signed knots (stated support = same face, solid; stated contradiction = opposite face, dashed). Face \u03b1 orange, face \u03b2 purple; red = frustrated edge. Faces are structural, not true/false.", fontsize=9.5)
plt.tight_layout(); plt.savefig("figs/fig3_knots_faces.png", dpi=170); plt.close()
# fig4 tick traces
fig, axes = plt.subplots(1, 3, figsize=(15, 3.6))
for ax, k in zip(axes, ["main|cold_uniform|s0", "main|cold_random|s3", "main|warm|s0"]):
    h = D[k]["history"]; t = [x["t"] for x in h]
    ax.plot(t, [x["commit"] for x in h], label="Oasis commit"); ax.plot(t, [x["recycle"] for x in h], label="recycle"); ax.plot(t, [x["n_clusters"] for x in h], label="clusters")
    ax2 = ax.twinx(); ax2.plot(t, [x["pressure"] for x in h], "k:", label="damper pressure"); ax2.set_ylabel("pressure", fontsize=7)
    ax.scatter([x["t"] for x in h if x["isolated"]], [0.5] * sum(1 for x in h if x["isolated"]), marker="|", color="r", s=80, label="delta isolate")
    ax.set_title(f"{k}: {D[k]['status']} at tick {D[k]['ticks']}", fontsize=8); ax.legend(fontsize=6, loc="upper right"); ax.set_xlabel("tick")
plt.tight_layout(); plt.savefig("figs/fig4_ticks.png", dpi=160); plt.close()
print("ok")
