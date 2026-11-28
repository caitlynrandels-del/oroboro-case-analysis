#!/usr/bin/env python3
"""t111u overlays. (1) composite Bay map; (2) composite timeline. Everything is read from the node/overlay files and the pass JSONs.
No current vectors computed; schematic overlays are labelled with their source; distances are between named reference points on the map only."""
import json, math, sys
D = "/workspace/oroboro-research/state_summary/peterson_pass/"; sys.path.insert(0, D)
src = open(D + "make_geo_map.py").read().split("fig, ax = plt.subplots")[0]; exec(src)       # water polygons + BERK/BULB/PTIS/BROOKS_* (same data as the pass-1 map)
import matplotlib.dates as mdates
from datetime import datetime, date
import overlay_p as ov
P1 = json.load(open(D + "peterson_pass_result.json"))["A_primary"]; P2 = json.load(open(D + "peterson_pass2_result.json"))["P2_A_overlay_warm"]
CMP = json.load(open(D + "pass_comparison.json"))["P2_A_overlay_warm"]
deg = {}
for n in P2["nodes"]: deg[n["id"]] = n
links = {g: len(v[1]) for g, v in ov.G.items()}
d_cheng_feagin = km(BROOKS_S, BULB)
# ------------------------------------------------ (1) composite geographic overlay
fig = plt.figure(figsize=(11, 7.4), dpi=200)
ax = fig.add_axes([0.005, 0.045, 0.64, 0.915]); ax.set_facecolor("#f1ead8")
for p in paths: ax.add_patch(PathPatch(p, fc="#bcd7ea", ec="none", lw=0))
ax.set_xlim(BB[0], BB[1]); ax.set_ylim(BB[2], BB[3]); ax.set_aspect(1 / coslat()); ax.set_xticks([]); ax.set_yticks([])
def badge(p, k, c, m="o", off=(0, 0)):
    ax.plot(*p, m, color=c, ms=8.5, mec="k", mew=0.7, zorder=8); ax.text(p[0], p[1], str(k), fontsize=5.8, ha="center", va="center", color="white", weight="bold", zorder=9)
badge(BERK, 1, "#2d6a4f", "s"); badge(BROOKS_S, 3, "#9d4edd", "^"); badge(PTIS, 4, "#d00000"); badge(BULB, 6, "#e07a00", "D")
conner = (PTIS[0] + 0.0004, PTIS[1] + 0.0085); badge(conner, 5, "#d00000", "P")
ax.add_patch(Ellipse(BROOKS_C, 0.040, 0.0165, fill=False, ls=(0, (3, 2)), ec="#7b2cbf", lw=1.0, zorder=5)); ax.text(BROOKS_C[0] - 0.021, BROOKS_C[1] + 0.0105, "2", fontsize=7, color="#7b2cbf", weight="bold")
ax.add_patch(FancyArrowPatch(BROOKS_S, (PTIS[0] - 0.003, PTIS[1] - 0.0045), connectionstyle="arc3,rad=-0.15", arrowstyle="-|>", mutation_scale=9, lw=1.1, color="#6a040f", zorder=4))
ax.add_patch(FancyArrowPatch((BROOKS_S[0] + 0.012, BROOKS_S[1] + 0.0035), (BROOKS_S[0] + 0.0055, BROOKS_S[1] + 0.0155), connectionstyle="arc3,rad=0.9", arrowstyle="-|>", mutation_scale=9, lw=1.1, ls=(0, (4, 2)), color="#0b5d8a", zorder=4))
ax.text(-122.348, 37.8885, "7", fontsize=7, color="#6a040f", weight="bold"); ax.text(-122.3865, 37.9145, "8", fontsize=7, color="#0b5d8a", weight="bold")
# trial-evidence chips beside the marina (position within the marina not given by sources)
chips = ["a  Dec 24: parking receipt 12:54 pm", "b  Dec 28: dogs at the marina", "c  Jan 5-27: five trips"]
for i, t in enumerate(chips):
    ax.text(BERK[0] + 0.004, BERK[1] - 0.0045 - 0.0048 * i, t, fontsize=5.4, ha="left", va="center", zorder=9, bbox=dict(boxstyle="round,pad=0.15", fc="#e8f5ec", ec="#2d6a4f", lw=0.5))
ax.annotate("", xy=(BERK[0] + 0.0035, BERK[1] - 0.0045), xytext=BERK, arrowprops=dict(arrowstyle="-", color="#2d6a4f", lw=0.6))
# pass-1 frustrated edge F1 (Cheng <-> Feagin 2015) and the scientific-claim 'delta'
ax.plot([BROOKS_S[0], BULB[0]], [BROOKS_S[1], BULB[1]], color="#d00000", lw=1.3, ls=(0, (1, 1.2)), zorder=6, marker=None)
mx, my = (BROOKS_S[0] + BULB[0]) / 2, (BROOKS_S[1] + BULB[1]) / 2
ax.annotate("F1: pass-1 frustrated edge\n(Cheng <-> Feagin-2015 'partial agreement')\nreference-point gap %.1f km (map\ngeometry only, not a body path)" % d_cheng_feagin, xy=(mx, my), xytext=(-122.3555, 37.9115), fontsize=5.6, color="#d00000", ha="center",
            arrowprops=dict(arrowstyle="-", color="#d00000", lw=0.6), bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d00000", lw=0.6), zorder=9)
# off-map: Modesto
ax.annotate("9 warehouse / 10 residence:\nModesto, about 90 miles east\n(opinion) -- off this map; no\nstreet address used", xy=(BB[1] - 0.0005, 37.8935), xytext=(-122.2995, 37.9125), fontsize=5.5, ha="center", color="#333",
            arrowprops=dict(arrowstyle="-|>", color="#333", lw=0.9), bbox=dict(boxstyle="round,pad=0.2", fc="#f5f5f5", ec="#555", lw=0.5), zorder=9)
x0, y0 = BB[0] + 0.006, BB[2] + 0.004; dl = 2.0 / (111.32 * coslat()); ax.plot([x0, x0 + dl], [y0, y0], "k-", lw=2); ax.text(x0 + dl / 2, y0 + 0.0012, "2 km", ha="center", fontsize=6)
ax.annotate("N", xy=(BB[1] - 0.006, BB[3] - 0.004), xytext=(BB[1] - 0.006, BB[3] - 0.012), ha="center", fontsize=8, arrowprops=dict(arrowstyle="-|>", color="k"))
ax.set_title("Overlay 1: composite Bay map (speculative structural; approximate; no verdict)", fontsize=8.5)
lg = fig.add_axes([0.655, 0.045, 0.34, 0.915]); lg.axis("off"); lg.set_xlim(0, 1); lg.set_ylim(0, 1)
rows = [
 ("1", "Berkeley Marina", "T.marina_trips, T.dog_marina, T.dog_defense, T.fishing_story", "G.berkeley_marina"),
 ("2", "Brooks Island fishing area (ring is schematic)", "T.fishing_story, T.boat_search", "G.brooks_area"),
 ("3", "Brooks Island south tip: Cheng's estimate for Conner", "T.cheng", "G.brooks_area"),
 ("4", "Point Isabel: Laci's remains (Apr 14, 2003)", "T.bodies, T.clothing", "G.laci_recovery"),
 ("5", "Conner's remains ~1 mile from the tip (direction only; Apr 13)", "T.bodies, T.devore", "G.conner_recovery"),
 ("6", "Albany Bulb: Feagin's most probable origin", "P.feagin, P.feagin15", "G.feagin_origin"),
 ("7", "Cheng path (schematic, from Exh. 3 / Order)", "T.cheng, P.cheng_decl", "G.cheng_path"),
 ("8", "Feagin flow (schematic, from Exh. 3)", "P.feagin", "G.feagin_origin"),
 ("9", "Warehouse, Modesto (off map)", "V.boat_storage, T.anchor, T.cement_*, TA.theory", "G.warehouse"),
 ("10", "Residence, Modesto (off map)", "TA.moved, TA.cover_gas, T.no_forced", "G.home"),
]
lg.text(0, 0.995, "Legend: place / linked claim nodes / overlay anchor (pass-2 gate)", fontsize=6.6, weight="bold", va="top")
y = 0.96
for k, lab, nodes, g in rows:
    gate = deg[g]["gate"]
    lg.text(0, y, k, fontsize=6.2, weight="bold", va="top"); lg.text(0.07, y, lab, fontsize=6.0, va="top"); lg.text(0.07, y - 0.026, f"{nodes}  [{g}: {links[g]} links, {gate}]", fontsize=5.0, va="top", color="#444"); y -= 0.062
lg.text(0, y - 0.005, "Pass-1 results shown on the overlay", fontsize=6.6, weight="bold", va="top"); y -= 0.035
f1 = [f for f in P1["mesh"]["frustrated"]]
lg.text(0, y, "F1  T.cheng <-> P.feagin15 (drawn red, dotted)\nF2  T.cement <-> T.cement_workbench (warehouse;\n      off map, shown on the timeline)", fontsize=5.6, va="top"); y -= 0.075
lg.text(0, y, "Scientific-claim deltas (pass-1 contradict edges):\n  T.cheng vs P.feagin (7 vs 8)\n  T.cheng vs P.feagin15\n  D.order_feagin vs P.feagin (Order denies the claim)\nFetal-age deltas are on the timeline overlay.", fontsize=5.6, va="top"); y -= 0.115
lg.text(0, y, "Overlay marks and chips: only where a source names the place.\nChips a-c: position inside the marina is not given.\nNo current vectors computed or invented.", fontsize=5.4, va="top", color="#333"); y -= 0.075
lg.text(0, y, "Pass 1 vs pass 2 (A, warm start): frustrated edges %d -> %d\n(new %d, resolved %d); gate changes among original\nnodes %d; clusters %d -> %d." % (len(CMP["frustrated_p1"]), len(CMP["frustrated_p2"]), len(CMP["new_frustrated"]), len(CMP["resolved_frustrated"]), CMP["n_gate_changes"], CMP["n_clusters"][0], CMP["n_clusters"][1]), fontsize=5.6, va="top", weight="bold")
fig.text(0.01, 0.006, "Water: U.S. Census TIGER/Line 2023 AREAWATER (public domain). Places: (c) OpenStreetMap contributors (ODbL) via Nominatim. Trial facts: Cal. Sup. Ct. People v. Peterson (2020), Order of Apr 27, 2026, Exh. 3 (Feagin).", fontsize=5.4, color="#333")
fig.savefig(D + "maps/fig_overlay_geo.png"); plt.close(fig)
json.dump(dict(cheng_south_tip_to_albany_bulb_km=d_cheng_feagin, cheng_south_tip_to_albany_bulb_mi=d_cheng_feagin / 1.609344), open(D + "maps/overlay_measurements.json", "w"))
# ------------------------------------------------ (2) composite timeline overlay
CAT = dict(frey=("#c2185b", "Amber Frey calls / recordings"), boat=("#1565c0", "boat purchase / storage"), vehicle=("#00897b", "vehicles / trailer"), tarp=("#ef6c00", "tarp / boat cover / umbrellas"),
           recovery=("#b71c1c", "recoveries"), trial=("#555555", "trial / arrest / verdict"), filing=("#6a1b9a", "post-conviction filings"), ruling=("#2e7d32", "rulings / opinions"))
LANES = list(CAT)
FRUST_NODES = {"T.cheng", "P.feagin15", "T.cement", "T.cement_workbench"}
D_ = lambda s: datetime.fromisoformat(s)
panels = [("A  Nov 19, 2002 - Jan 31, 2003 (days)", "2002-11-15", "2003-02-03"), ("B  Feb 2003 - Dec 2004 (months)", "2003-03-20", "2004-12-31"), ("C  2015 - 2026 (post-conviction)", "2015-06-01", "2026-09-30")]
fig, axs = plt.subplots(4, 1, figsize=(11, 11.2), dpi=200, gridspec_kw=dict(height_ratios=[3.0, 1.15, 2.4, 2.4])); order = {}
EVs = sorted(ov.EV, key=lambda e: (e[0], e[1]))
for i, e in enumerate(EVs): order[i] = i + 1
SHORT = dict(frey="Frey calls/recordings", boat="boat purchase/storage", vehicle="vehicles/trailer", tarp="tarp/cover/umbrellas", recovery="recoveries", trial="trial/arrest/verdict", filing="filings", ruling="rulings/opinions")
panels4 = [panels[0], ("A2  Conner's date of death as stated in each source (first-pass scientific-claim deltas)", panels[0][1], panels[0][2]), panels[1], panels[2]]
for ax, (title, a, b) in zip(axs, panels4):
    ax.set_xlim(D_(a), D_(b)); ax.grid(axis="x", color="#ddd", lw=0.5); ax.set_title(title, fontsize=7.8, loc="left"); ax.tick_params(axis="x", labelsize=6)
    ax.xaxis.set_major_locator(mdates.AutoDateLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d, %Y" if title[0] == "A" else "%b %Y" if title.startswith("B") else "%Y"))
    if title.startswith("A2"):
        ax.set_ylim(-0.6, 3.6); ax.set_yticks([3, 2, 1, 0]); ax.set_yticklabels(["DeVore (trial)", "Doubilet (2025)", "Jeanty (2015)", "defense expert (trial)"], fontsize=6)
        cols = ["#444", "#6a1b9a", "#6a1b9a", "#444"]
        for (lab, s_, e_, nid, sr), yy, cc in zip(ov.SCI, [3, 2, 1, 0], cols):
            if nid == "T.defense_ga": ax.annotate("", xy=(D_(b), yy), xytext=(D_(s_), yy), arrowprops=dict(arrowstyle="-|>", color=cc, lw=3, alpha=0.6)); ax.text(D_("2003-01-08"), yy + 0.28, "'after Christmas' (opinion; no end date given - open-ended)", fontsize=5.4)
            elif s_ == e_: ax.plot(D_(s_), yy, "D", color=cc, ms=6, zorder=5); ax.text(D_(s_) + (D_(b) - D_(a)) * 0.012, yy, lab.split(": ", 1)[1].split(" (")[0] if False else "Jan 3, 2003 ('correct' formula)", fontsize=5.4, va="center")
            else:
                ax.barh(yy, D_(e_) - D_(s_), left=D_(s_), height=0.3, color=cc, alpha=0.8); ax.text(D_(e_) + (D_(b) - D_(a)) * 0.012, yy, "Dec 21-24, 2002 (avg Dec 23)" if nid == "T.devore" else "Dec 28, 2002 - Jan 5, 2003", fontsize=5.4, va="center")
        continue
    ax.set_ylim(-0.7, len(LANES) - 0.2); ax.set_yticks(range(len(LANES))); ax.set_yticklabels([SHORT[l] for l in LANES], fontsize=6)
    for s_, e_, lab, cat, nodes, srcl in EVs:
        k = order[EVs.index((s_, e_, lab, cat, nodes, srcl))]; ds, de = D_(s_), D_(e_)
        if de < D_(a) or ds > D_(b): continue
        yy = LANES.index(cat); c = CAT[cat][0]; hit = bool(set(nodes) & FRUST_NODES)
        if (de - ds).days < 1: ax.plot(ds, yy, "o", color=c, ms=8, mec="red" if hit else "k", mew=1.8 if hit else 0.5, zorder=5); xt = ds
        else: ax.barh(yy, (min(de, D_(b)) - max(ds, D_(a))), left=max(ds, D_(a)), height=0.35, color=c, alpha=0.55, ec="red" if hit else c, lw=1.8 if hit else 0.5, zorder=4); xt = max(ds, D_(a)) + (min(de, D_(b)) - max(ds, D_(a))) / 2
        ax.text(xt, yy + 0.27, str(k), fontsize=5.8, ha="center", color="black", zorder=6, weight="bold")
fig.suptitle("Overlay 2: composite timeline, Nov 2002 onward (speculative structural; sourced dates only; no verdict)", fontsize=9, y=0.995)
txt = "\n".join(f"{order[i]:>2}. {e[0] if e[0]==e[1] else e[0]+' to '+e[1]} - {e[2]}  [{e[5]}]" for i, e in enumerate(EVs))
fig.text(0.01, 0.003, "red outline = endpoint of a pass-1 frustrated edge (F1 Cheng-Feagin2015 -> trial period / 2015 filing; F2 cement debris-workbench -> Dec 27 / Order).\n" + txt, fontsize=4.9, va="bottom", family="monospace", linespacing=1.2)
fig.subplots_adjust(left=0.14, right=0.985, top=0.965, bottom=0.255, hspace=0.5)
fig.savefig(D + "maps/fig_overlay_timeline.png"); print("ok", d_cheng_feagin)
