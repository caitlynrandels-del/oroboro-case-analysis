#!/usr/bin/env python3
"""3-D topo-bathymetry figures (t115u). Real DEM (NOAA NCEI CUDEM 1/9"), points draped at sampled DEM values, schematic paths draped on sampled DEM.
SPECULATIVE path tracing only; no verdict; no computed currents."""
import json, math, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D
from pyproj import Transformer
D = "/workspace/oroboro-research/state_summary/peterson_pass/"; O = D + "maps/"
TS = json.load(open(D + "topo/topo_samples.json")); TP = json.load(open(D + "topo/topo_pass_result.json"))
Z = np.load(D + "topo/cudem_subset.npy").astype(float); meta = json.load(open(D + "topo/cudem_subset_meta.json")); a, b, c, d, e, f = meta["transform"]; st = meta["step"]
U = Transformer.from_crs("EPSG:4269", "EPSG:26910", always_xy=True); E0, N0 = U.transform(-122.415, 37.855)
rows, cols = Z.shape; jj, ii = np.meshgrid(np.arange(cols), np.arange(rows))
LON = c + (jj * st + st / 2) * a; LAT = f + (ii * st + st / 2) * e
EX, NY = U.transform(LON, LAT); X = (EX - E0) / 1000; Y = (NY - N0) / 1000
def km(lon, lat): x, y = U.transform(lon, lat); return (x - E0) / 1000, (y - N0) / 1000
cm = LinearSegmentedColormap.from_list("tb", [(0, "#08306b"), (0.35, "#4292c6"), (0.49, "#c6dbef"), (0.5, "#e9e2c3"), (0.6, "#a6c48a"), (0.8, "#7a8f4f"), (1, "#8c6d46")])
P = TS["points"]
STY = {"berkeley_marina": ("s", "#222"), "brooks_centre": ("^", "#7b2cbf"), "brooks_summit": ("^", "#7b2cbf"), "brooks_south_tip": ("^", "#9d4edd"), "albany_bulb": ("D", "#e07a00"),
       "point_isabel": ("*", "#d00000"), "conner_mark": ("*", "#ff6b6b"), "cheng_anchor": ("X", "#6a040f"), "feagin_nw_brooks": ("P", "#0b5d8a"), "richmond_marina_bay": ("s", "#666"),
       "brooks_tiger_centre": ("o", "#bbb"), "marina_entrance": ("o", "#222")}
PC = {"boat_route": ("#222", "-"), "cheng": ("#6a040f", "-"), "feagin": ("#0b5d8a", "--")}
def surf(ax, ve, s=2, zclip=None, xlim=None, ylim=None):
    Zs = Z.copy()
    if zclip: Zs = np.clip(Zs, None, zclip)
    m = np.ones_like(Zs, bool)
    if xlim: m &= (X >= xlim[0]) & (X <= xlim[1]) & (Y >= ylim[0]) & (Y <= ylim[1])
    r = np.where(m.any(1))[0]; q = np.where(m.any(0))[0]; sl = (slice(r[0], r[-1] + 1, s), slice(q[0], q[-1] + 1, s))
    nrm = TwoSlopeNorm(vmin=-15, vcenter=0, vmax=max(20, zclip or 120)); col = cm(nrm(np.clip(Zs[sl], -15, zclip or 120)))
    ls = matplotlib.colors.LightSource(315, 45); col = ls.shade_rgb(col[..., :3], Zs[sl], vert_exag=ve / 30, blend_mode="soft")
    ax.plot_surface(X[sl], Y[sl], Zs[sl], facecolors=col, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, zorder=0)
    xr = np.ptp(X[sl]); yr = np.ptp(Y[sl]); zr = (np.nanmax(Zs[sl]) - np.nanmin(Zs[sl])) / 1000 * ve
    ax.set_box_aspect((xr, yr, zr)); ax.set_xlabel("x: east (km, UTM 10N)", fontsize=6); ax.set_ylabel("y: north (km)", fontsize=6); ax.set_zlabel(f"elevation (m, NAVD88)\nvertical exaggeration {ve}x", fontsize=6)
    ax.tick_params(labelsize=5)
def drape(ax, labels=True, keys=None, fs=5):
    for k, p in P.items():
        if keys and k not in keys: continue
        x, y = km(p["lon"], p["lat"]); mk, cl = STY[k]
        ax.plot([x, x], [y, y], [p["cudem_m"], p["cudem_m"] + 12], color=cl, lw=0.6)
        ax.scatter([x], [y], [p["cudem_m"] + 12], marker=mk, s=28, c=cl, edgecolors="k", linewidths=0.4, depthshade=False, zorder=10)
        if labels: ax.text(x, y, p["cudem_m"] + 16, f"{k.replace('_', ' ')}\n{p['cudem_m']:+.1f} m" + (" (schem.)" if p["schematic"] else ""), fontsize=fs, ha="center", zorder=11)
    for k, pa in TS["paths"].items():
        xy = [km(*q) for q in pa["lonlat"]]; cl, ls = PC[k]
        ax.plot([q[0] for q in xy], [q[1] for q in xy], np.array(pa["z"]) + 1.5, color=cl, ls=ls, lw=1.3, zorder=9)
        ax.scatter([xy[-1][0]], [xy[-1][1]], [pa["z"][-1] + 1.5], marker=">", s=14, c=cl, depthshade=False)
    t = np.linspace(0, 2 * np.pi, 120); bc = P["brooks_centre"]; r = 1.25 / 111.32
    ring = [(bc["lon"] + r * np.cos(s) / math.cos(math.radians(37.9)), bc["lat"] + r * np.sin(s)) for s in t]
    xy = [km(*q) for q in ring]; ax.plot([q[0] for q in xy], [q[1] for q in xy], np.full(len(xy), 0.5), color="#7b2cbf", ls=":", lw=1)
legend = [Line2D([], [], color="#222", lw=1.3, label="marina to reported fishing area (via harbor entrance; schematic)"), Line2D([], [], color="#6a040f", lw=1.3, label="Cheng: anchor point to recovery shore (schematic)"),
          Line2D([], [], color="#0b5d8a", lw=1.3, ls="--", label="Feagin: counter-clockwise loop from Cheng's point to NW of Brooks Island (schematic; no vectors)"), Line2D([], [], color="#7b2cbf", lw=1, ls=":", label="reported fishing area 'near Brooks Island' (schematic band)")]
SRC = "DEM: NOAA NCEI CUDEM 1/9 arc-second topobathy tile ncei19_n38x00_w122x50_2022v1 (~2.7 x 3.4 m; NAVD88), rendered at ~22-27 m; points sampled at native resolution. Paths are drawn from source descriptions; heights along them are sampled from the DEM."
# Figure T1: overview, several views
fig = plt.figure(figsize=(11, 9), dpi=200)
for k, (ttl, el, az, ve, lab) in enumerate([("Oblique from the south-west (VE 10x)", 30, -120, 10, False), ("Oblique from the north-west (VE 10x)", 32, 150, 10, False), ("Near-plan view (VE 10x)", 72, -90, 10, True), ("Low view from the south across the water (VE 25x, land clipped at 40 m)", 12, -95, 25, False)]):
    ax = fig.add_subplot(2, 2, k + 1, projection="3d", computed_zorder=False); surf(ax, ve, s=3, zclip=40 if ve == 25 else None); drape(ax, labels=lab, fs=4.2); ax.view_init(el, az); ax.set_title(ttl, fontsize=8)
fig.legend(handles=legend, loc="lower center", ncol=2, fontsize=6.5, frameon=False, bbox_to_anchor=(0.5, 0.025))
fig.suptitle("Path-trace stage: sourced places draped on real topo-bathymetry (speculative; schematic paths; no verdict)", fontsize=10); fig.text(0.01, 0.006, SRC, fontsize=5.4)
fig.subplots_adjust(left=0, right=1, top=0.95, bottom=0.07, wspace=0, hspace=0.05); fig.savefig(O + "fig_topo3d_views.png"); plt.close(fig)
# Figure T2: zoom on the embayment (Brooks Island / Point Isabel / Albany Bulb / marina), bathymetry emphasised
fig = plt.figure(figsize=(11, 5.2), dpi=200)
for k, (el, az) in enumerate([(28, -125), (25, 60)]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d", computed_zorder=False); surf(ax, 60, s=1, zclip=12, xlim=(3.5, 10.2), ylim=(0.5, 7.6)); drape(ax, labels=(k == 0), keys=[x for x in P if x != "richmond_marina_bay"], fs=4.6)
    ax.view_init(el, az); ax.set_title(f"Embayment zoom, vertical exaggeration 60x, land clipped at +12 m ({'from SW' if k == 0 else 'from NE'})", fontsize=7.5)
fig.legend(handles=legend, loc="lower center", ncol=2, fontsize=6.5, frameon=False); fig.text(0.01, 0.005, SRC, fontsize=5.4)
fig.subplots_adjust(left=0, right=1, top=0.93, bottom=0.1, wspace=0); fig.savefig(O + "fig_topo3d_embayment.png"); plt.close(fig)
# Figure T3: DEM-sampled profiles along the schematic paths
fig, axs = plt.subplots(1, 3, figsize=(11, 2.9), dpi=200)
for ax, (k, pa) in zip(axs, TS["paths"].items()):
    cl, ls = PC[k]; dd = np.array(pa["dist_km"]); zz = np.array(pa["z"])
    ax.fill_between(dd, zz, -14, where=zz < 0, color="#c6dbef"); ax.fill_between(dd, zz, -14, where=zz >= 0, color="#e9e2c3"); ax.plot(dd, zz, color=cl, ls=ls, lw=1.2); ax.axhline(0, color="#555", lw=0.5)
    ax.set_ylim(-14, max(16, zz.max() + 2)); ax.set_xlabel("distance along schematic path (km)", fontsize=7); ax.set_ylabel("DEM elevation (m, NAVD88)", fontsize=7); ax.tick_params(labelsize=6)
    ax.set_title(f"{k}: {pa['length_km']:.1f} km; water median {np.median(zz[zz < 0]):.1f} m, min {zz.min():.1f} m", fontsize=7)
fig.suptitle("Heights sampled from the DEM along the three schematic paths (the paths are drawn from source descriptions, not tracks or computed drift)", fontsize=8); fig.tight_layout(); fig.savefig(O + "fig_topo_profiles.png"); plt.close(fig)
# Figure T4/T5: lattice over the terrain
def lattice_fig(name, fn, ztitle, zlab):
    L = TP[name]; pos = L["pos"]; ch = L["charges"]; fl = L["frustrated_loops"]; knot = {n for l in fl if "lattice" not in l["kinds"] for n in l["nodes"]}
    LAY = 25.0; BASE = 60.0
    def xyz(s): return s[0] + 0.5, s[1] + 0.5, BASE + LAY * s[2]
    fig = plt.figure(figsize=(11, 5.6), dpi=200)
    for k, (el, az) in enumerate([(24, -118), (8, -90)]):
        ax = fig.add_subplot(1, 2, k + 1, projection="3d", computed_zorder=False); surf(ax, 10, s=3, zclip=60)
        for e in L["lattice_edges"]:
            p, q = xyz(pos[e["a"]]), xyz(pos[e["b"]]); ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color="#999", lw=0.35)
        for l in fl:
            if "lattice" in l["kinds"]: continue
            pts = [xyz(pos[n]) for n in l["nodes"]] + [xyz(pos[l["nodes"][0]])]; ax.plot(*zip(*pts), color="#ff00cc", lw=2.2, zorder=12)
        for nid, s in pos.items():
            x, y, z = xyz(s); colr = "#f28e2b" if ch.get(nid, 1) > 0 else "#2f6db5"
            ax.scatter([x], [y], [z], s=(30 if nid in knot else 9), c=colr, edgecolors=("#ff00cc" if nid in knot else "k"), linewidths=(1.0 if nid in knot else 0.2), depthshade=False)
            if nid in knot and k == 0: ax.text(x, y, z + 8, nid, fontsize=4.5)
        for g in ("G.berkeley_marina", "G.brooks_area", "G.laci_recovery", "G.conner_recovery", "G.cheng_path", "G.feagin_origin"):
            s = TP["cells"][g]; x, y = s[0] + 0.5, s[1] + 0.5; zt = np.nanmax(np.where((X >= s[0]) & (X < s[0] + 1) & (Y >= s[1]) & (Y < s[1] + 1), Z, np.nan))
            ax.plot([x, x], [y, y], [min(zt, 60), BASE - LAY], color="#444", lw=0.5, ls=":")
        ax.text(11.5, 1.5, BASE, "Modesto column\n(off the DEM,\nnot to scale)", fontsize=5); ax.text(-1.5, 3, BASE, "document band\n+ time spine\n(no place)", fontsize=5)
        ax.set_xlim(-4.5, 12.5); ax.set_ylim(-0.5, 8.5); ax.set_box_aspect((17, 9, 6)); ax.set_zlabel(zlab, fontsize=6); ax.view_init(el, az)
        ax.set_title(ztitle + (" (oblique)" if k == 0 else " (side, from the south)"), fontsize=7.5)
    fig.legend(handles=[Line2D([], [], marker="o", ls="", mfc="#f28e2b", mec="k", label="Na site (+1)"), Line2D([], [], marker="o", ls="", mfc="#2f6db5", mec="k", label="Cl site (-1)"),
                        Line2D([], [], color="#999", lw=0.8, label="lattice bond (opposite charge required)"), Line2D([], [], color="#ff00cc", lw=2, label="frustrated knot (odd loop)"),
                        Line2D([], [], color="#444", ls=":", lw=0.8, label="drop line: map anchor cell to its DEM surface")], loc="lower center", ncol=5, fontsize=6.3, frameon=False)
    fig.text(0.01, 0.005, "Lattice x/y = real UTM 10N km in 1-km cells (cell centre plotted); terrain = CUDEM 1/9\" at VE 10x, land clipped at 60 m; lattice layers are stacked above the terrain for visibility (layer spacing is not a height). " + SRC[:60], fontsize=5)
    fig.subplots_adjust(left=0, right=1, top=0.93, bottom=0.09, wspace=0); fig.savefig(O + fn); plt.close(fig)
lattice_fig("L1T_time", "fig_topo_lattice_L1T.png", "L1T: NaCl lattice on real x/y, z = time window w1..w8", "terrain m (VE 10x) | lattice layers = w1..w8")
lattice_fig("L3D_depth", "fig_topo_lattice_L3D.png", "L3D depth-aware: z = DEM depth band at the anchor (0 = below -3 m ... 4 = above +10 m)", "terrain m (VE 10x) | lattice layers = depth bands")
print("topo figs ok")
