#!/usr/bin/env python3
import json, sys, math, io
D = "/workspace/oroboro-research/state_summary/peterson_pass/"; sys.path.insert(0, D)
import numpy as np
src = open(D + "make_geo_map.py").read().split("fig, ax = plt.subplots")[0]; exec(src)       # water polygons (paths, BB, coslat)
import mesh3d as M
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.lines import Line2D
R = json.load(open(D + "peterson_3d_result.json")); A = json.load(open(D + "peterson_3d_analysis.json"))
# ---- floor texture: the Bay map rendered once as an image, placed on z = -1 in cell units
KX = 111.32 * M.COS / M.CELL; KY = 110.57 / M.CELL
x0, x1 = (BB[0] - M.LON0) * KX, (BB[1] - M.LON0) * KX; y0, y1 = (BB[2] - M.LAT0) * KY, (BB[3] - M.LAT0) * KY
f2 = plt.figure(figsize=(3.0, 3.0 * (y1 - y0) / (x1 - x0)), dpi=60); a2 = f2.add_axes([0, 0, 1, 1]); a2.set_facecolor("#f1ead8"); f2.patch.set_facecolor("#f1ead8")
for p in paths: a2.add_patch(PathPatch(p, fc="#bcd7ea", ec="none"))
a2.set_xlim(BB[0], BB[1]); a2.set_ylim(BB[2], BB[3]); a2.axis("off"); f2.canvas.draw(); img = np.asarray(f2.canvas.buffer_rgba()).astype(float) / 255; plt.close(f2)
img = img[::-1]; ny, nx = img.shape[:2]; XX, YY = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
DOMM = dict(trial="o", phone="v", vehicle="s", tarp="^", claim="D", disposition="P", party="X", open="*", overlay_space="h", overlay_time="h")
DOM = {n["id"]: n["domain"] for n in M.NP.N + M.OV.N}
NA, CL = "#e07a00", "#2b6cb0"
def P(s): return (s[0] + 0.5, s[1] + 0.5, s[2])
KEYL = {"T.cheng": "T.cheng", "P.feagin15": "P.feagin15", "P.feagin": "P.feagin", "T.cement": "T.cement", "T.cement_workbench": "cement_workbench", "T.cement_trailer": "cement_trailer", "T.dog_marina": "dogs", "T.bodies": "T.bodies",
        "P.doubilet": "P.doubilet", "T.devore": "T.devore", "G.berkeley_marina": "G.marina", "G.laci_recovery": "G.Pt Isabel", "G.feagin_origin": "G.Albany Bulb", "G.warehouse": "G.warehouse (Modesto)", "D.order_all": "D.order_all", "TA.truck_dec24": "tarp/truck"}
def scene(ax, name, frust_nodes=(), labels=True, show_claim=True, show_lattice=True, charges=None, elev=22, azim=-62, hide=()):
    pos = {k: tuple(v) for k, v in R[name]["pos"].items()}; res = R[name + "_warm"]["result"]; ch = res["mesh"]["charges"] if charges is None else charges
    ax.plot_surface(XX, YY, np.full_like(XX, -1.0), facecolors=img[..., :3], rstride=1, cstride=1, shade=False, zorder=0, linewidth=0, antialiased=False)
    fr = {frozenset((f["a"], f["b"])) for f in res["mesh"]["frustrated"] if f["type"] == "lattice"}
    if show_lattice:
        for e in R[name]["lattice_edges"]:
            p, q = P(pos[e["a"]]), P(pos[e["b"]]); isf = frozenset((e["a"], e["b"])) in fr
            ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color="#d00000" if isf else "#b9b9b9", lw=1.6 if isf else 0.6, ls="--" if isf else "-", zorder=2)
    if show_claim:
        fstr = {frozenset((f["a"], f["b"])) for f in res["mesh"]["frustrated"] if f["type"] != "lattice"}
        import peterson_pass as PP
        for e in PP.edges_p.E:
            if e["type"] not in ("support", "contradict"): continue
            p, q = P(pos[e["a"]]), P(pos[e["b"]]); isf = frozenset((e["a"], e["b"])) in fstr
            col = "#c0392b" if e["type"] == "contradict" else "#2e8b57"
            ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color="#ff00cc" if isf else col, lw=2.4 if isf else 0.7, alpha=1 if isf else 0.55, zorder=3)
    for n, s in pos.items():
        p = P(s); c = NA if ch.get(n, 1) > 0 else CL
        ax.scatter([p[0]], [p[1]], [p[2]], marker=DOMM[DOM[n]], s=26, c=c, edgecolors="k", linewidths=0.4, depthshade=False, zorder=5)
        if labels and n in KEYL: ax.text(p[0], p[1], p[2] + 0.35, KEYL[n], fontsize=4.8, ha="center", zorder=6)
    ax.set_xlabel("x: east (2-km cells; map)", fontsize=6, labelpad=-4); ax.set_ylabel("y: north (2-km cells; map)", fontsize=6, labelpad=-4); ax.set_zlabel("z: time window (ordinal)", fontsize=6, labelpad=-4)
    ax.set_zticks(range(-1, 8)); ax.set_zticklabels(["map"] + [f"w{i}" for i in range(1, 9)], fontsize=5); ax.tick_params(axis="x", labelsize=5, pad=-4); ax.tick_params(axis="y", labelsize=5, pad=-4)
    xs = [P(s)[0] for s in pos.values()]; ys = [P(s)[1] for s in pos.values()]
    ax.set_xlim(min(xs) - 0.5, max(xs) + 0.5); ax.set_ylim(min(ys) - 0.5, max(ys) + 0.5); ax.set_zlim(-1, 8)
    if 'x' in hide: ax.set_xlabel(''); ax.set_xticks([])
    if 'y' in hide: ax.set_ylabel(''); ax.set_yticks([])
    if 'z' in hide: ax.set_zlabel(''); ax.set_zticks([])
    ax.view_init(elev=elev, azim=azim)
    try: ax.set_box_aspect((max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, 6))
    except Exception: pass
legend = [Line2D([], [], marker="o", color="w", mfc=NA, mec="k", ms=6, label="Na site (+1, her BFS charge)"), Line2D([], [], marker="o", color="w", mfc=CL, mec="k", ms=6, label="Cl site (-1)"),
          Line2D([], [], color="#c0392b", lw=1, label="contradict edge"), Line2D([], [], color="#2e8b57", lw=1, label="support edge"), Line2D([], [], color="#ff00cc", lw=2.4, label="frustrated claim edge (loop)"),
          Line2D([], [], color="#b9b9b9", lw=1, label="lattice bond (rock-salt, opposite required)"), Line2D([], [], color="#d00000", lw=1.6, ls="--", label="frustrated lattice bond")]
# ---- figure 1: L1 four views
fig = plt.figure(figsize=(11, 9), dpi=200)
for k, (ttl, el, az, hd) in enumerate([("Isometric", 24, -62, ()), ("Top (x-y = map; colour = charge)", 90, -90, ("z",)), ("Side x-z (east vs time)", 0, -90, ("y",)), ("Side y-z (north vs time)", 0, 0, ("x",))]):
    ax = fig.add_subplot(2, 2, k + 1, projection="3d"); scene(ax, "L1_parity_matched", elev=el, azim=az, labels=(k in (0, 1)), hide=hd); ax.set_title(ttl, fontsize=7.5, pad=0)
fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, 0.02), ncol=4, fontsize=6, frameon=False)
fig.suptitle("3-D rock-salt mesh, embedding L1 (parity-matched): Peterson claim nodes + overlay anchors (speculative structural; no verdict)", fontsize=8.5, y=0.985)
fig.text(0.01, 0.003, "Axes: x,y = approximate map position in 2-km cells (Bay base map on the z = map floor; non-spatial claims sit in a labelled 'document band' west of the map, Modesto items in an off-scale east column); z = ordinal time window w1..w8 (not linear time). Sites alternate charge (rock-salt); she defines the rule, not the coordinates.", fontsize=5, color="#333")
fig.subplots_adjust(left=0.0, right=1.0, top=0.95, bottom=0.085, wspace=0.0, hspace=0.04); fig.savefig(D + "maps/fig_3d_L1_views.png"); plt.close(fig)
# ---- figure 2: L2 frustration + L1 vs L2
fig = plt.figure(figsize=(11, 5.4), dpi=200)
for k, (nm, ttl) in enumerate([("L1_parity_matched", "L1 parity-matched: 2 frustrated loops, 0 lattice bonds frustrated"), ("L2_natural", "L2 natural placement: %d frustrated edges (BFS), index <= %d" % (len(R["L2_natural_warm"]["result"]["mesh"]["frustrated"]), A["L2_natural"]["fi_ub"]))]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d"); scene(ax, nm, elev=24, azim=-62, labels=False); ax.set_title(ttl, fontsize=7.2, pad=0)
fig.legend(handles=legend, loc="lower center", ncol=4, fontsize=6, frameon=False)
fig.suptitle("Frustration on the lattice: parity-matched vs natural placement (structural; claim sides vs rock-salt alternation)", fontsize=8.5, y=0.99)
fig.subplots_adjust(left=0.0, right=1.0, top=0.93, bottom=0.08, wspace=0.0); fig.savefig(D + "maps/fig_3d_L2_frustration.png"); plt.close(fig)
# ---- figure 3: the frustrated loops (L1)
pos = {k: tuple(v) for k, v in R["L1_parity_matched"]["pos"].items()}; loops_ = [l for l in A["frustrated_loops"]["L1_parity_matched"] if "lattice" not in l["kinds"]]
fig = plt.figure(figsize=(11, 4.6), dpi=200)
for k, l in enumerate(loops_):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d"); nodes = l["nodes"]; ch = R["L1_parity_matched_warm"]["result"]["mesh"]["charges"]
    ring = nodes + nodes[:1]
    for u, v, kd in zip(ring[:-1], ring[1:], l["kinds"]):
        p, q = P(pos[u]), P(pos[v]); ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color="#c0392b" if kd == "contradict" else "#2e8b57", lw=2.4, ls="-" if kd == "contradict" else "--")
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + 0.15, kd, fontsize=5.5, ha="center")
    for n in nodes:
        p = P(pos[n]); ax.scatter([p[0]], [p[1]], [p[2]], s=60, c=NA if ch.get(n, 1) > 0 else CL, edgecolors="k", depthshade=False); ax.text(p[0], p[1], p[2] + 0.2, n + f"\\n(x{pos[n][0]},y{pos[n][1]},w{pos[n][2]+1 if pos[n][2]>=0 else 'map'})", fontsize=5.5, ha="center")
    ax.set_xlabel("x east (cells)", fontsize=6); ax.set_ylabel("y north (cells)", fontsize=6); ax.set_zlabel("z time window", fontsize=6); ax.tick_params(labelsize=5); ax.view_init(elev=22, azim=-55)
    ax.set_title(f"Frustrated loop {k+1}: {l['len']}-cycle, odd number of 'opposite' relations", fontsize=7)
fig.suptitle("The two frustrated loops, located in the 3-D lattice (L1). A loop is frustrated when no +/- assignment can satisfy every relation around it", fontsize=8.5, y=0.99)
fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02, wspace=0.05); fig.savefig(D + "maps/fig_3d_frustrated_loops.png"); plt.close(fig)
print("figs ok")
