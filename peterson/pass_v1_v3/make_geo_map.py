#!/usr/bin/env python3
"""Geographic map (schematic overlays only where sources describe them). Water: US Census TIGER/Line 2023 AREAWATER (public domain).
Point coordinates: OpenStreetMap place nodes/ways via Nominatim (c) OpenStreetMap contributors, ODbL. No current vectors are computed or invented."""
import shapefile, zipfile, io, glob, math, json
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Ellipse, FancyArrowPatch
D = "/workspace/oroboro-research/state_summary/peterson_pass/"
BB = (-122.405, -122.285, 37.845, 37.935)       # lon0, lon1, lat0, lat1
def coslat(): return math.cos(math.radians(37.89))
def km(p, q): return math.hypot((p[0]-q[0])*111.32*coslat(), (p[1]-q[1])*110.57)
paths = []; island = None
for z in sorted(glob.glob(D + "data/tl_2023_*_areawater.zip")):
    zf = zipfile.ZipFile(z); base = [n for n in zf.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(zf.read(base + ".shp")), dbf=io.BytesIO(zf.read(base + ".dbf")), shx=io.BytesIO(zf.read(base + ".shx")))
    for sr in r.iterShapeRecords():
        bb = sr.shape.bbox
        if bb[2] < BB[0] or bb[0] > BB[1] or bb[3] < BB[2] or bb[1] > BB[3] or sr.record["AWATER"] < 1e6: continue
        pts = np.array(sr.shape.points); parts = list(sr.shape.parts) + [len(pts)]
        verts, codes = [], []
        for a, b in zip(parts[:-1], parts[1:]):
            ring = pts[a:b]; verts += list(ring); codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 2) + [Path.CLOSEPOLY]
            # Brooks Island = interior ring near (-122.36, 37.898)
            if np.all((ring[:, 0] > -122.38) & (ring[:, 0] < -122.34) & (ring[:, 1] > 37.89) & (ring[:, 1] < 37.905)) and len(ring) > 10:
                if island is None or np.ptp(ring[:, 0]) * np.ptp(ring[:, 1]) > np.ptp(island[:, 0]) * np.ptp(island[:, 1]): island = ring
        paths.append(Path(verts, codes))
assert island is not None, "Brooks Island ring not found"
# ---- places (OSM/Nominatim coordinates; labelled approximate) ----
BERK = (-122.3130528, 37.8678664)             # Berkeley Marina (OSM node 2767529734)
BULB = (-122.3256723, 37.8902548)             # Albany Bulb (OSM way 27771166, centroid)
PTIS = (-122.3246935, 37.9007336)             # Point Isabel Regional Shoreline (OSM way 10324698, centroid)
i_s = island[:, 1].argmin(); BROOKS_S = tuple(island[i_s]); i_e = island[:, 0].argmax(); BROOKS_E = tuple(island[i_e])
BROOKS_C = ((island[:,0].min()+island[:,0].max())/2, (island[:,1].min()+island[:,1].max())/2); print("island bbox", island[:,0].min(), island[:,0].max(), island[:,1].min(), island[:,1].max(), len(island))
meas = dict(
  marina_to_point_isabel_km=km(BERK, PTIS), brooks_south_tip_to_point_isabel_km=km(BROOKS_S, PTIS), brooks_east_edge_to_point_isabel_km=km(BROOKS_E, PTIS),
  brooks_south_tip_to_marina_km=km(BROOKS_S, BERK), albany_bulb_to_point_isabel_km=km(BULB, PTIS))
meas_mi = {k.replace("_km", "_mi"): v / 1.609344 for k, v in meas.items()}
fig, ax = plt.subplots(figsize=(8.2, 7.0), dpi=200)
ax.set_facecolor("#f1ead8")
for p in paths: ax.add_patch(PathPatch(p, fc="#bcd7ea", ec="none", lw=0))
ax.set_xlim(BB[0], BB[1]); ax.set_ylim(BB[2], BB[3]); ax.set_aspect(1 / coslat())
ax.set_xticks([]); ax.set_yticks([])
def pt(p, m, c, label, xt, ha="left", fs=7.2, ms=6):
    ax.plot(*p, m, color=c, ms=ms, mec="k", mew=0.6, zorder=6)
    ax.annotate(label, xy=p, xytext=xt, fontsize=fs, ha=ha, va="center", zorder=7, arrowprops=dict(arrowstyle="-", color="#555", lw=0.6),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#999", lw=0.5, alpha=0.92))
pt(BERK, "s", "#2d6a4f", "Berkeley Marina (launch point;\nparking receipt 12:54 pm,\nper Cal. Sup. Ct. 2020)", (-122.2995, 37.8545), ha="center")
pt(BROOKS_S, "^", "#9d4edd", "Brooks Island, southern tip\n(Cheng's estimated location for Conner,\nper Cal. Sup. Ct. 2020)", (-122.402, 37.8855), ha="left")
pt(PTIS, "o", "#d00000", "Point Isabel: Laci's remains found\nApr 14, 2003 (per Cal. Sup. Ct. 2020)", (-122.2985, 37.9035), ha="center")
pt(BULB, "D", "#e07a00", "Albany Bulb (Feagin: most probable origin\n'south of Point Isabel, around the\nAlbany Bulb', Exh. 3)", (-122.3035, 37.8785), ha="center")
ax.text(-122.368, 37.9025, "Brooks\nIsland", fontsize=7, ha="center", style="italic", color="#444", zorder=7)
# Peterson's reported fishing area: 'near Brooks Island' (opinion) -> dashed ring around island, schematic
ax.add_patch(Ellipse(BROOKS_C, 0.040, 0.0165, fill=False, ls=(0, (3, 2)), ec="#7b2cbf", lw=1.0, zorder=5))
ax.text(-122.402, 37.9115, "Peterson's reported fishing area:\n'near ... Brooks Island' (schematic ring)", fontsize=6.5, color="#7b2cbf", ha="left")
# Conner: direction only
ax.annotate("Conner's remains found Apr 13, 2003 on the east shore,\nnorth of Laci's location (precise point not given\nin the sources read)", xy=(PTIS[0] + 0.0004, PTIS[1] + 0.0085), xytext=(-122.332, 37.9275), fontsize=6.5, ha="center",
            arrowprops=dict(arrowstyle="-|>", color="#d00000", lw=0.9), bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d00000", lw=0.6))
# schematic descriptions (NOT computed currents)
ax.add_patch(FancyArrowPatch(BROOKS_S, (PTIS[0] - 0.003, PTIS[1] - 0.0045), connectionstyle="arc3,rad=-0.15", arrowstyle="-|>", mutation_scale=9, lw=1.1, ls="-", color="#6a040f", zorder=4))
ax.text(-122.347, 37.8805, "Cheng at trial: body anchored 'between Brooks Island\nand Berkeley Marina', migrated north to discovery\nsite (schematic, from description in Exh. 3)", fontsize=6.2, color="#6a040f", ha="center", va="top")
ax.add_patch(FancyArrowPatch((BROOKS_S[0] + 0.012, BROOKS_S[1] + 0.0035), (BROOKS_S[0] + 0.0055, BROOKS_S[1] + 0.0155), connectionstyle="arc3,rad=0.9", arrowstyle="-|>", mutation_scale=9, lw=1.1, ls=(0, (4, 2)), color="#0b5d8a", zorder=4))
ax.text(-122.3835, 37.9195, "Feagin (Delft3D): flow in the embayment 'nearly always\ncounter-clockwise'; a body from Cheng's point would reach\n'northwest of Brooks Island' (schematic, from Exh. 3; no vectors computed)", fontsize=6, color="#0b5d8a", ha="left", va="bottom")
for name, xy in [("BERKELEY", (-122.296, 37.855)), ("ALBANY", (-122.298, 37.8875)), ("RICHMOND", (-122.298, 37.915)), ("San Francisco Bay", (-122.385, 37.865))]:
    ax.text(*xy, name, fontsize=6.5, color="#777", ha="center", style="italic", alpha=0.9)
# scale bar (2 km)
x0, y0 = BB[0] + 0.006, BB[2] + 0.004; dl = 2.0 / (111.32 * coslat())
ax.plot([x0, x0 + dl], [y0, y0], "k-", lw=2); ax.text(x0 + dl / 2, y0 + 0.0012, "2 km", ha="center", fontsize=6.5)
ax.annotate("N", xy=(BB[1] - 0.006, BB[3] - 0.004), xytext=(BB[1] - 0.006, BB[3] - 0.012), ha="center", fontsize=8, arrowprops=dict(arrowstyle="-|>", color="k"))
ax.set_title("San Francisco Bay, east shore: places named in the Peterson sources (approximate; speculative structural map)", fontsize=8.5)
fig.text(0.01, 0.005, "Water polygons: U.S. Census Bureau TIGER/Line 2023 AREAWATER (public domain). Place coordinates: (c) OpenStreetMap contributors (ODbL), via Nominatim.\n"
         "Marks are approximate and only where a source names the place; dashed/arrow overlays are schematic readings of source descriptions, not computed currents.", fontsize=5.6, color="#333")
fig.subplots_adjust(left=0.01, right=0.99, top=0.96, bottom=0.05)
fig.savefig(D + "maps/fig_geo_map.png"); json.dump(dict(coords=dict(berkeley_marina=BERK, albany_bulb=BULB, point_isabel=PTIS, brooks_south_tip=BROOKS_S, brooks_east_edge=BROOKS_E), measured_km=meas, measured_mi=meas_mi), open(D + "maps/geo_measurements.json", "w"), indent=1)
print(json.dumps(dict(measured_mi=meas_mi, brooks_s=BROOKS_S, brooks_e=BROOKS_E), indent=1))
