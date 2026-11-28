import sys, os, json, pickle, glob, zipfile, io, math, collections
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cases, geo_ramsey as GR
OUT = HERE + "/out"; FIG = HERE + "/figs"; os.makedirs(FIG, exist_ok=True)
S = json.load(open(OUT + "/summary.json")); A = pickle.load(open(OUT + "/arrays.pkl", "rb"))
cr, cp = cases.build_ramsey(), cases.build_peterson()
PAL = ["#1f6f8b", "#d1495b", "#edae49", "#66a182", "#8e6bbf", "#e07a5f", "#3d405b", "#81b29a", "#b56576", "#6d597a"]
def ccol(names): 
    u = [n for n in dict.fromkeys(names) if n != "single"]; return {n: PAL[k % len(PAL)] for k, n in enumerate(u)} | {"single": "#b8b8b8"}
# ---------------- Ramsey floors ----------------
def fig_floors():
    W = cr.wires; fl = {"B": -1, "M": 0, "S": 1, "T": 2}; names = {"B": "Basement", "M": "Main floor", "S": "Second floor", "T": "Third floor"}
    persons = ["JonBenet", "Patsy", "John", "Burke", "Officer French", "Friend White"]; pcol = {p: PAL[k % len(PAL)] for k, p in enumerate(persons)}
    fig = plt.figure(figsize=(11, 11), dpi=160); gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 0.8])
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    ov = [o for o in S["overlaps"]["ramsey"]["overlaps"] if o["unlinked"] and o["precision"] <= 60 and not ("T.found" in o["nodes_a"] and "T.found" in o["nodes_b"])]
    for ax, (f, lv) in zip(axs, fl.items()):
        rooms = [k for k, v in GR.ROOM.items() if v[0] == f and k != "offsite"]
        for k in rooms:
            x, y, _ = GR.xyz(k); inf = k in GR.INFERRED; ax.scatter([x], [y], s=26, marker="s", facecolor="none" if inf else "#555", edgecolor="#555", lw=0.9, zorder=2)
            ax.annotate(k[2:].replace("_", " "), (x, y), fontsize=5.8, color="#444", xytext=(3, 3), textcoords="offset points")
        for p in persons:
            allp = [w for w in W if w["track"] == p]
            for a_, b_ in zip(allp[:-1], allp[1:]):
                if GR.LEVEL.get(a_["place"]) == lv and GR.LEVEL.get(b_["place"]) == lv and a_["place"] != b_["place"] and "offsite" not in (a_["place"], b_["place"]):
                    pa, pb = GR.xyz(a_["place"]), GR.xyz(b_["place"]); ax.annotate("", xy=pb[:2], xytext=pa[:2], arrowprops=dict(arrowstyle="->", color=pcol[p], lw=1.4, ls="--" if b_["flag"] == "window" else "-"))
            for w in allp:
                if GR.LEVEL.get(w["place"]) == lv and w["place"] != "offsite": x, y, _ = GR.xyz(w["place"]); ax.scatter([x], [y], s=46, color=pcol[p], zorder=3, alpha=0.9, edgecolor="k", lw=0.3)
        for w in [w for w in W if w["kind"] == "object" and GR.LEVEL.get(w["place"]) == lv]:
            x, y, _ = GR.xyz(w["place"]); ax.scatter([x], [y], s=18, marker="^", color="#999", zorder=2)
        for o in ov:
            if GR.LEVEL.get(o["place_a"]) == lv: x, y, _ = GR.xyz(o["place_a"]); ax.scatter([x], [y], s=190, marker="*", facecolor="none", edgecolor="#c0392b", lw=1.1, zorder=4)
        ax.set_xlim(8, 40); ax.set_ylim(-26, -3); ax.set_aspect("equal"); ax.set_title(names[f] + f"  (z = {lv * 3} m; schematic)", fontsize=9); ax.tick_params(labelsize=6); ax.grid(alpha=0.2)
    ax = fig.add_subplot(gs[2, :])
    for p in persons:
        allp = [w for w in W if w["track"] == p and w["place"] != "offsite"]
        xs = [GR.xyz(w["place"])[0] for w in allp]; zs = [GR.xyz(w["place"])[2] for w in allp]; ax.plot(xs, zs, "-o", color=pcol[p], lw=1.1, ms=4, alpha=0.85, label=p)
    for lv in (-3, 0, 3, 6): ax.axhline(lv, color="#ccc", lw=0.6)
    ax.set_yticks([-3, 0, 3, 6]); ax.set_yticklabels(["basement", "main", "second", "third"], fontsize=7); ax.set_xlabel("x (m, schematic)", fontsize=8); ax.set_title("Elevation: every person's waypoints in order of time (lines join consecutive waypoints, including unobserved gaps)", fontsize=8.5); ax.legend(fontsize=6.5, ncol=6, loc="upper left"); ax.grid(alpha=0.2); ax.tick_params(labelsize=7)
    fig.suptitle("Ramsey house: traces on SCHEMATIC floor coordinates. Dashed = time window only; open squares = inferred room position; red star = tight unlinked overlap", fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.97]); fig.savefig(FIG + "/ramsey_floors.png"); plt.close(fig)
def fig_3d(case, an, key, title, fn, scale, unit):
    from mpl_toolkits.mplot3d import Axes3D  # noqa
    P = an["pos_mean"]; names = [S[key]["labels"][i] for i in case.ids]; col = ccol(names)
    fig = plt.figure(figsize=(8, 6.5), dpi=170); ax = fig.add_subplot(111, projection="3d")
    xyz = P * np.array([scale, scale, scale / case.zs]); 
    for n in col:
        m = [i for i, nn in enumerate(names) if nn == n]
        ax.scatter(xyz[m, 0], xyz[m, 1], xyz[m, 2], s=22 if n != "single" else 10, color=col[n], label=f"{n} ({len(m)})", alpha=0.9 if n != "single" else 0.5)
    ax.set_xlabel(f"x ({unit})", fontsize=7); ax.set_ylabel(f"y ({unit})", fontsize=7); ax.set_zlabel("z (m)" if case.name == "ramsey" else "z (m)", fontsize=7); ax.tick_params(labelsize=6)
    ax.legend(fontsize=6.5, loc="upper left"); ax.set_title(title, fontsize=9); ax.view_init(24, -60); fig.tight_layout(); fig.savefig(FIG + "/" + fn); plt.close(fig)
def fig_pplan(case, an, key, fn):
    P = an["pos_mean"] * case.rs / 1000.0; names = [S[key]["labels"][i] for i in case.ids]; col = ccol(names)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8), dpi=170)
    for ax, (xl, yl, ttl) in zip(axs, (((-5, 125), (-30, 8), "Whole extent: marina origin at left, Modesto about 118 km east"), ((108, 122), (-30, -18), "Zoom on the Modesto-side nodes (km from the marina)"))):
        for n in col:
            m = [i for i, nn in enumerate(names) if nn == n]
            ax.scatter(P[m, 0], P[m, 1], s=26 if n != "single" else 12, color=col[n], label=f"{n} ({len(m)})" if ax is axs[0] else None, alpha=0.9 if n != "single" else 0.55, edgecolor="k", lw=0.2)
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_title(ttl, fontsize=8.5); ax.set_xlabel("east of the marina (km)", fontsize=8); ax.set_ylabel("north of the marina (km)", fontsize=8); ax.grid(alpha=0.25); ax.tick_params(labelsize=7)
    axs[0].scatter([0], [0], marker="D", s=50, facecolor="none", edgecolor="#c0392b", label="Berkeley Marina (origin)"); axs[0].scatter([118], [-22.7], marker="D", s=50, facecolor="none", edgecolor="#555", label="Modesto (city level)")
    axs[0].legend(fontsize=6, ncol=2, loc="lower center"); fig.tight_layout(); fig.savefig(FIG + "/" + fn); plt.close(fig)
def fig_coassoc(an, case, key, fn, title):
    co = an["co_mean"]; names = [S[key]["labels"][i] for i in case.ids]
    order = sorted(range(case.N), key=lambda i: (names[i] == "single", names[i], -an["gate_all"][i, 2]))
    fig, ax = plt.subplots(figsize=(6.8, 6.2), dpi=170); im = ax.imshow(co[np.ix_(order, order)], cmap="viridis", vmin=0, vmax=1); plt.colorbar(im, fraction=0.04, label="co-membership (mean over default runs)")
    bounds = np.cumsum([sum(1 for i in order if names[i] == n) for n in dict.fromkeys(names[i] for i in order)]); 
    for b in bounds[:-1]: ax.axhline(b - 0.5, color="w", lw=0.4); ax.axvline(b - 0.5, color="w", lw=0.4)
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([]); fig.tight_layout(); fig.savefig(FIG + "/" + fn); plt.close(fig)
def fig_stability():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), dpi=170, sharex=False)
    for ax, key, ttl in zip(axs, ("ramsey", "peterson"), ("Ramsey", "Peterson")):
        v = [x for x in S[key]["variants"] if x["variant"] != "default"]; v.sort(key=lambda x: x["rand_vs_default"])
        ax.barh([x["variant"] for x in v], [x["rand_vs_default"] for x in v], color="#1f6f8b"); ax.set_xlim(0.5, 1.0); ax.set_title(f"{ttl}: Rand index of each configuration's consensus vs default", fontsize=8.5); ax.tick_params(labelsize=7); ax.grid(axis="x", alpha=0.3)
    fig.tight_layout(); fig.savefig(FIG + "/stability.png"); plt.close(fig)
def fig_midi(key, fn, title):
    rows = S["midi"][key]["rows"]; fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=170)
    sc = ax.scatter([r["onset"] for r in rows], [r["pitch"] for r in rows], c=[r["vel"] for r in rows], s=[18 + r["vel"] * 0.9 for r in rows], cmap="magma_r", edgecolor=["#c0392b" if r["capture"] else "none" for r in rows], lw=0.9)
    plt.colorbar(sc, label="velocity = min(127, round(127 x salience / p90))"); ax.set_xlabel("onset = dense rank of event-time start", fontsize=8); ax.set_ylabel("pitch (position rule)", fontsize=8); ax.set_title(title + "  (red ring = Paradox capture, vel > 75)", fontsize=9)
    ax.grid(alpha=0.25); ax.tick_params(labelsize=7); fig.tight_layout(); fig.savefig(FIG + "/" + fn); plt.close(fig)
def fig_binary():
    B = S["binary"]["ramsey"]; w = B["windows"]; fig, axs = plt.subplots(2, 1, figsize=(9, 5.2), dpi=170, sharex=True)
    x = [r["a"] for r in w]; axs[0].plot(x, [r["rho_Z"] for r in w], color="#1f6f8b"); 
    for k, c in zip(("wikipedia_prose", "court_order_prose"), ("#999", "#c0a060")): pass
    axs[0].set_ylabel("rho_Z (DEFLATE / bits)", fontsize=8); axs[1].plot(x, [r["case_rate"] for r in w], color="#d1495b"); axs[1].set_ylabel("case-plane transition rate", fontsize=8); axs[1].set_xlabel("character offset in the note (window 120, step 60)", fontsize=8)
    for a in axs: a.grid(alpha=0.25); a.tick_params(labelsize=7)
    wh = B["whole"]; axs[0].axhline(wh["rho_Z"], color="#1f6f8b", ls=":", lw=0.8); fig.suptitle("Ramsey note: binary-condensed profile (representational transform, not evidence)", fontsize=9); fig.tight_layout(); fig.savefig(FIG + "/binary_note.png"); plt.close(fig)
def fig_peterson_map():
    import shapefile
    D = "/workspace/oroboro-research/state_summary/peterson_pass/"; BB = (-122.405, -122.285, 37.845, 37.935)
    fig, ax = plt.subplots(figsize=(7.4, 7.0), dpi=170); ax.set_facecolor("#f1ead8")
    for z in sorted(glob.glob(D + "data/tl_2023_*_areawater.zip")):
        zf = zipfile.ZipFile(z); base = [n for n in zf.namelist() if n.endswith(".shp")][0][:-4]
        r = shapefile.Reader(shp=io.BytesIO(zf.read(base + ".shp")), dbf=io.BytesIO(zf.read(base + ".dbf")), shx=io.BytesIO(zf.read(base + ".shx")))
        for sr in r.iterShapeRecords():
            bb = sr.shape.bbox
            if bb[2] < BB[0] or bb[0] > BB[1] or bb[3] < BB[2] or bb[1] > BB[3] or sr.record["AWATER"] < 1e6: continue
            pts = np.array(sr.shape.points); parts = list(sr.shape.parts) + [len(pts)]; verts, codes = [], []
            for a, b in zip(parts[:-1], parts[1:]):
                ring = pts[a:b]; verts += list(ring); codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 2) + [Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts, codes), fc="#cfe3ee", ec="#8fb3c7", lw=0.4))
    # tank coords (m east/north of the marina) -> lon/lat (local equirectangular about the marina)
    lat0, lon0 = 37.8678664, -122.3130528; kx = 111320 * math.cos(math.radians(lat0)); ky = 110570
    def ll(p): return (lon0 + p[0] / kx, lat0 + p[1] / ky)
    names = [S["peterson"]["labels"][i] for i in cp.ids]; col = ccol(names); P = A["pet"]["pos_mean"] * cp.rs
    for i, i_id in enumerate(cp.ids):
        x, y = ll(P[i]); 
        if BB[0] < x < BB[1] and BB[2] < y < BB[3]: ax.scatter([x], [y], s=34 if names[i] != "single" else 16, color=col[names[i]], edgecolor="k", lw=0.3, zorder=4, alpha=0.9)
    tr = collections.defaultdict(list)
    for w in cp.wires: tr[w["track"]].append(w)
    for k, (tname, ws) in enumerate(tr.items()):
        if tname not in ("Scott Peterson", "Laci Peterson", "Conner Peterson", "Scent dogs (Trimble, T.J.)", "Boat (14-ft aluminum)"): continue
        pts = [ll(cp.wire_xyz(w["place"])) for w in ws]; pts_in = [p for p in pts if BB[0] < p[0] < BB[1] and BB[2] < p[1] < BB[3]]
        for p in pts_in: ax.scatter([p[0]], [p[1]], marker="D", s=40, facecolor="none", edgecolor="#c0392b" if tname == "Scott Peterson" else "#2c3e50", lw=1.1, zorder=5)
    for nm, key in (("Berkeley Marina", "berkeley_marina"), ("Point Isabel", "point_isabel"), ("Brooks Island", "brooks_centre"), ("Albany Bulb", "albany_bulb"), ("Conner site (approx.)", "conner_mark"), ("Cheng model point", "cheng_anchor")):
        p = ll(cp.pts[key]); ax.annotate(nm, p, fontsize=6.5, xytext=(4, 4), textcoords="offset points", color="#222")
    ax.set_xlim(BB[0], BB[1]); ax.set_ylim(BB[2], BB[3]); ax.set_aspect(1 / math.cos(math.radians(lat0))); ax.tick_params(labelsize=6); ax.grid(alpha=0.2)
    h = [plt.Line2D([], [], marker="o", ls="", color=col[n], label=n) for n in col if any(nn == n for nn in names)] + [plt.Line2D([], [], marker="D", ls="", mfc="none", mec="#c0392b", label="trace waypoint")]
    ax.legend(handles=h, fontsize=6, loc="lower left", ncol=2); ax.set_title("Peterson: steady-state positions by emergent cluster and trace waypoints (Bay Area; Modesto is ~118 km east, off-map)", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG + "/peterson_map.png"); plt.close(fig)
if __name__ == "__main__":
    fig_floors(); fig_3d(cr, A["ram"], "ramsey", "Ramsey tank: steady-state positions (metres, schematic), coloured by emergent cluster", "ramsey_3d.png", cr.rs, "m")
    fig_pplan(cp, A["pet"], "peterson", "peterson_plan.png")
    fig_coassoc(A["ram"], cr, "ramsey", "coassoc_ramsey.png", "Ramsey: co-membership across 16 default runs"); fig_coassoc(A["pet"], cp, "peterson", "coassoc_peterson.png", "Peterson: co-membership across 16 default runs")
    fig_stability(); fig_midi("ramsey", "midi_ramsey.png", "Ramsey: MIDI encoding"); fig_midi("peterson", "midi_peterson.png", "Peterson: MIDI encoding"); fig_binary(); fig_peterson_map(); print("figs done")
