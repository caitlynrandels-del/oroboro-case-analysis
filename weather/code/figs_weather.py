import sys, os, json, pickle, zipfile, io
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import shapefile
from shapely import wkt
sys.path.insert(0, "/workspace/ecosystem"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as BC, midi_eval
from sklearn.metrics import roc_curve
R = "/workspace/weather-eco"; OUT = R + "/out"; FIG = R + "/figs"
A = pickle.load(open(OUT + "/analysis.pkl", "rb")); M = json.load(open(OUT + "/metrics.json")); C = json.load(open(OUT + "/clim.json")); df = A["env"]
DAYS = list(A["days"]); EVENT = [d for d in DAYS if d.startswith("E")]
plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
z = zipfile.ZipFile(R + "/data/raw/basemap/ne_50m_admin_1_states_provinces_lakes.zip"); nm = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
sr = shapefile.Reader(shp=io.BytesIO(z.read(nm + ".shp")), dbf=io.BytesIO(z.read(nm + ".dbf"))); STATES = []
for s in sr.shapes():
    pts = np.array(s.points); parts = list(s.parts) + [len(pts)]
    for a, b in zip(parts[:-1], parts[1:]): STATES.append(pts[a:b])
def basemap(ax, ext):
    for p in STATES:
        if p[:, 0].max() < ext[0] or p[:, 0].min() > ext[1] or p[:, 1].max() < ext[2] or p[:, 1].min() > ext[3]: continue
        ax.plot(p[:, 0], p[:, 1], color="#999999", lw=0.4, zorder=1)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect(1 / np.cos(np.radians((ext[2] + ext[3]) / 2)))
    ax.set_xticks([]); ax.set_yticks([])
DNCOL = {4: "#d4a017", 5: "#e8761c", 6: "#d62728", 7: "#9467bd", 8: "#000000"}
def day_extent(d):
    D = BC.load_day(d); t = [(x["lon0"], x["lat0"]) for x in D["tor"]]
    if len(t) > 5: lo = np.array(t); return (lo[:, 0].min() - 3.5, lo[:, 0].max() + 3.5, lo[:, 1].min() - 2.5, lo[:, 1].max() + 2.5), D
    c = D["outlook"][0]["cats"]; g = [wkt.loads(x["geom"]) for x in c if x["dn"] >= 4] or [wkt.loads(x["geom"]) for x in c]; b = np.array([x.bounds for x in g]); return (b[:, 0].min() - 1, b[:, 2].max() + 1, b[:, 1].min() - 1, b[:, 3].max() + 1), D
# ---- Fig 1: study days
fig, axs = plt.subplots(2, 4, figsize=(15, 8.4)); fig.subplots_adjust(wspace=0.08, hspace=0.22, bottom=0.14)
for ax, d in zip(axs.ravel(), DAYS):
    ext, D = day_extent(d); basemap(ax, ext); B = D["env"][1]
    m = ax.pcolormesh(B["lon"], B["lat"], np.where(B["stp"] > 0.05, B["stp"], np.nan), cmap="YlOrBr", vmin=0, vmax=4, shading="nearest", alpha=0.85, zorder=2)
    for k, ls in ((0, "-"), (2, "--")):
        for c in D["outlook"][k]["cats"]:
            if c["dn"] >= 4:
                g = wkt.loads(c["geom"]); geoms = list(g.geoms) if hasattr(g, "geoms") else [g]
                for gg in geoms: x, y = gg.exterior.xy; ax.plot(x, y, color=DNCOL[c["dn"]], lw=1.0, ls=ls, zorder=3)
    for t in D["tor"]: ax.plot([t["lon0"], t["lon1"]], [t["lat0"], t["lat1"]], color="#1f1f8f", lw=1.1, zorder=4)
    ax.set_title(f"{d}  {D['meta']['day']}\n{'event' if d[0]=='E' else 'control'}; {len(D['tor'])} NCEI tornado records", fontsize=8)
cax = fig.add_axes([0.3, 0.075, 0.4, 0.015]); cb = fig.colorbar(m, cax=cax, orientation="horizontal"); cb.set_label("fixed-layer STP (block max, HRRR 21Z f00) [ADAPTATION]")
fig.legend(handles=[Line2D([], [], color="#1f1f8f", lw=1.2, label="NCEI tornado tracks"), Line2D([], [], color="#e8761c", lw=1.2, label="SPC outlook ENH (13Z solid, 20Z dashed)"), Line2D([], [], color="#d4a017", lw=1.2, label="SLGT"), Line2D([], [], color="#d62728", lw=1.2, label="MDT")], loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.0))
fig.savefig(FIG + "/fig1_study_days.png", bbox_inches="tight"); plt.close(fig)
# ---- Fig 2: ROC + AUC bars
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2)); ax = axs[0]
lab = {"B1_stp": "B1 STP (baseline)", "B2_outlook": "B2 SPC outlook cat (baseline)", "B3_comp": "B3 ingredient composite", "S_patch": "Tank blind patch-mean (reduced model)", "S_null": "Permuted-environment null"}
for s, c in zip(lab, ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#7f7f7f"]):
    ok = df[s].notna(); f, t, _ = roc_curve(df.y[ok], df[s][ok]); ax.plot(f, t, color=c, label=f"{lab[s]}  AUC {M['pooled_all'][s]['auc']:.2f}", ls="--" if s == "S_null" else "-")
ax.plot([0, 1], [0, 1], color="#bbbbbb", lw=0.6); ax.set_xlabel("false positive rate"); ax.set_ylabel("true positive rate"); ax.set_title("All 8 study days, env nodes (label: tornado begins within 60 km, 3 h)"); ax.legend(fontsize=6.5, loc="lower right")
ax = axs[1]; x = np.arange(len(lab)); w = 0.38
for k, (key, off, col) in enumerate((("pooled_all", -w / 2, "#4c78a8"), ("pooled_event", w / 2, "#f58518"))):
    v = [M[key][s]["auc"] for s in lab]; lo = [M[key][s]["auc"] - M[key][s]["lo"] for s in lab]; hi = [M[key][s]["hi"] - M[key][s]["auc"] for s in lab]
    ax.bar(x + off, v, w, yerr=[lo, hi], color=col, label="all days" if k == 0 else "6 event days only", capsize=2)
ax.set_xticks(x); ax.set_xticklabels(["STP", "outlook", "composite", "tank patch", "null"], rotation=0); ax.axhline(0.5, color="#888", lw=0.6); ax.set_ylim(0.3, 1.0); ax.set_ylabel("AUC (bars: 90% interval, bootstrap over days)"); ax.legend(); ax.set_title("Skill vs baselines")
fig.tight_layout(); fig.savefig(FIG + "/fig2_roc.png", bbox_inches="tight"); plt.close(fig)
# ---- Fig 3: classes
tc = pd.read_csv(OUT + "/tornado_clusters.csv"); fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.3, 1])); ax = axs[0]
ax.scatter(df.shr6, df.mlcape, s=5, color="#cccccc", label="all sampled env nodes (60/day)")
ccol = {"H1": "#d62728", "H2": "#1f77b4", "H3": "#7f7f7f"}
for k in ("H1", "H2", "H3"):
    s = tc[tc.klass_raw == k]; ax.scatter(s.shr6, s.mlcape, s=14 + 6 * np.minimum(s.n_rec, 8), color=ccol[k], alpha=0.8, edgecolor="k", lw=0.3, label=f"{k}: tornado clusters (n={len(s)})")
ax.axvline(20, color="#444", lw=0.5, ls=":"); ax.axhline(500, color="#444", lw=0.5, ls=":"); ax.set_xlabel("0-6 km bulk shear at nearest HRRR block (m/s) [units ADAPTATION]"); ax.set_ylabel("MLCAPE (J/kg)"); ax.legend(fontsize=6.5); ax.set_title("Environment at tornado clusters vs sampled environments")
ax = axs[1]; bottom = np.zeros(len(DAYS))
for k in ("H1", "H2", "H3"):
    v = np.array([int(((tc.day == d) & (tc.klass_raw == k)).sum()) for d in DAYS]); ax.bar(DAYS, v, bottom=bottom, color=ccol[k], label=k); bottom += v
ax.set_ylabel("tornado clusters"); ax.legend(); ax.set_title("Hypothesis class per study day (raw nearest block)")
fig.tight_layout(); fig.savefig(FIG + "/fig3_classes.png", bbox_inches="tight"); plt.close(fig)
# ---- Fig 4: tank structure (E4 map + co-assoc) + stability
d = "E4"; D = A["days"][d]; ext, DD = day_extent(d); case = BC.build_case(DD); lbl = np.array(D["labels"]); fig = plt.figure(figsize=(13, 4.6)); ax = fig.add_subplot(1, 3, 1); basemap(ax, ext)
cm = plt.get_cmap("tab20"); mk = dict(env="o", tor="*", hw="s", warn="^", outlook="D", watch="P", mcd="X"); ul = {l: i for i, l in enumerate(sorted(set(lbl)))}
for i, k in enumerate(case.ids):
    n = case.node[k]
    if n["lon"] is None: continue
    ax.scatter(n["lon"], n["lat"], marker=mk[n["dom"]], s=70 if n["dom"] == "tor" else 18, color=cm(ul[lbl[i]] % 20), edgecolor="k", lw=0.3, zorder=3)
ax.set_title(f"{d}: whole-run patches (seed 1 of 8), colour = patch")
ax.legend(handles=[Line2D([], [], marker=m_, ls="", color="#888", label=k) for k, m_ in mk.items()], fontsize=6, loc="lower left", ncol=2)
ax = fig.add_subplot(1, 3, 2); co = D["co"]; order = np.lexsort((np.arange(len(lbl)), lbl)); im = ax.imshow(co[np.ix_(order, order)], cmap="Greys", vmin=0, vmax=1); ax.set_title(f"{d}: co-membership (mean of 8 seeds), ordered by patch"); ax.set_xticks([]); ax.set_yticks([]); fig.colorbar(im, ax=ax, shrink=0.7)
ax = fig.add_subplot(1, 3, 3); x = np.arange(len(DAYS)); ax.bar(x - 0.2, [M["predicates"]["P4"][q] for q in DAYS], 0.4, label="P4 seed-to-seed Rand", color="#4c78a8"); ax.bar(x + 0.2, [M["predicates"]["P1"][q] for q in DAYS], 0.4, label="P1 whole vs blind Rand (env nodes)", color="#f58518")
ax.axhline(0.9, color="#4c78a8", ls=":", lw=0.8); ax.axhline(0.8, color="#f58518", ls=":", lw=0.8); ax.set_xticks(x); ax.set_xticklabels(DAYS); ax.set_ylim(0.5, 1.0); ax.legend(fontsize=6.5, loc="lower right"); ax.set_title("Stability / equivalence predicates (dotted = threshold)")
fig.tight_layout(); fig.savefig(FIG + "/fig4_tank.png", bbox_inches="tight"); plt.close(fig)
# ---- Fig 5: outlook coverage
oc = pd.DataFrame(M["outlook_cov"]); fig, axs = plt.subplots(1, 2, figsize=(11, 3.8)); ax = axs[0]; lbls = ["13Z", "16:30Z", "20Z", "01Z+1"]
for _, r in oc.iterrows(): ax.plot(lbls, [r[f"in_ENHplus_{k}"] for k in range(4)], marker="o", label=r["day"])
ax.set_ylabel("share of tornado clusters inside ENH or higher"); ax.set_title("Outlook coverage of tornado clusters by issuance"); ax.legend(fontsize=6, ncol=2); ax.set_ylim(-0.02, 1.02)
ax = axs[1]; sh = []
for d in EVENT:
    cats = [o["cats"] for o in A["days"][d]["outlook"]]; row = []
    for k in range(3):
        a = cats[k]; b = cats[k + 1]; hi = max(a, key=lambda c: 0) if False else None
        la = {c: v for c, v in a.items()}; lb = b
        common = [c for c in la if c in lb]; top = common[-1] if common else None
        row.append(BC.hav_km(la[top][0], la[top][1], lb[top][0], lb[top][1]) if top else np.nan)
    sh.append(row)
sh = np.array(sh); x = np.arange(3)
for i, d in enumerate(EVENT): ax.plot(x, sh[i], marker="o", label=d)
ax.set_xticks(x); ax.set_xticklabels(["13Z->16:30Z", "16:30Z->20Z", "20Z->01Z"]); ax.set_ylabel("km shift of highest common category centroid"); ax.set_title("Outlook drift between issuances"); ax.legend(fontsize=6, ncol=2)
fig.tight_layout(); fig.savefig(FIG + "/fig5_outlook.png", bbox_inches="tight"); plt.close(fig); np.save(OUT + "/outlook_shift.npy", sh)
# ---- Fig 6: climatology
fig, axs = plt.subplots(1, 3, figsize=(14, 3.9), gridspec_kw=dict(width_ratios=[1, 1, 1.4])); ax = axs[0]; mo = np.arange(1, 13)
ax.bar(mo, [C["month_all"].get(str(m), 0) for m in mo], color="#c7d3e6", label="all"); ax.bar(mo, [C["month_ef2p"].get(str(m), 0) for m in mo], color="#4c78a8", label="EF/F2+")
for d in DAYS: ax.axvline(int(A["days"][d]["meta"]["day"][5:7]), color="#d62728" if d[0] == "E" else "#2ca02c", lw=0.8, ls=":")
ax.set_xlabel("month"); ax.set_ylabel("tornado count 2000-2024"); ax.set_title("Month (red = event days, green = controls)"); ax.legend(fontsize=6.5)
ax = axs[1]; hh = np.arange(24); ax.bar(hh, [C["hour_all"].get(str(h), 0) for h in hh], color="#c7d3e6"); ax.bar(hh, [C["hour_ef2p"].get(str(h), 0) for h in hh], color="#4c78a8"); ax.set_xlabel("local clock hour"); ax.set_title("Hour of day (SVRGIS local time)")
ax = axs[2]; H2 = np.array(C["hist_ef1p_2000_2024"]); ext = (-125, -66, 24, 50); basemap(ax, ext); ax.imshow(np.log10(H2.T + 1), origin="lower", extent=(-125, -66, 24, 50), cmap="Greys", aspect="auto", alpha=0.8, zorder=0)
ax.set_aspect(1 / np.cos(np.radians(37)))
for d in EVENT:
    D = BC.load_day(d); ax.scatter([t["lon0"] for t in D["tor"]], [t["lat0"] for t in D["tor"]], s=5, label=d, zorder=4)
ax.legend(fontsize=6, ncol=3, loc="lower left"); ax.set_title("EF1+ starts 2000-2024 (log density) with study-day starts")
fig.tight_layout(); fig.savefig(FIG + "/fig6_clim.png", bbox_inches="tight"); plt.close(fig)
# ---- Fig 7: MIDI (representational)
def encode(d):
    D = A["days"][d]; case = BC.build_case(BC.load_day(d)); s = np.asarray(D["s_mean"]); p90 = np.percentile(s, 90); vel = np.clip(np.rint(127 * s / p90), 0, 127).astype(int)
    P = np.asarray(D["pos"]); x = P[:, 0]; pitch = 36 + np.clip(((x - x.min()) / (np.ptp(x) + 1e-9) * 59).astype(int), 0, 59); order = {v: k for k, v in enumerate(sorted(set(np.round(case.t0, 6))))}; onset = np.array([order[round(v, 6)] for v in case.t0])
    rows = [dict(id=case.ids[i], dom=case.node[case.ids[i]]["dom"], vel=int(vel[i]), pitch=int(pitch[i]), onset=int(onset[i])) for i in range(case.N)]
    midi_eval.save(f"{R}/midi/{d}_whole_consensus.mid", rows); return pd.DataFrame(rows)
fig, axs = plt.subplots(1, 2, figsize=(12, 3.8)); dcol = dict(env="#8c564b", tor="#d62728", hw="#ff7f0e", warn="#9467bd", outlook="#2ca02c", watch="#17becf", mcd="#7f7f7f"); MD = {}
for ax, d in zip(axs, ["E4", "C2"]):
    r = encode(d); MD[d] = r
    for dom, g in r.groupby("dom"): ax.scatter(g.onset, g.pitch, s=g.vel / 2.5 + 3, color=dcol[dom], alpha=0.75, label=dom)
    ax.set_xlabel("onset (dense rank of event-time start)"); ax.set_ylabel("pitch (east-west position bin)"); ax.set_title(f"{d}: MIDI encoding (representational transform, not evidence); size = velocity")
axs[0].legend(fontsize=6, ncol=2); fig.tight_layout(); fig.savefig(FIG + "/fig7_midi.png", bbox_inches="tight"); plt.close(fig)
for d in DAYS:
    if d not in MD: MD[d] = encode(d)
summ = []
for d in DAYS:
    r = MD[d]
    for dom, g in r.groupby("dom"): summ.append(dict(day=d, dom=dom, n=len(g), vel_mean=float(g.vel.mean()), captures=int((g.vel > 75).sum())))
pd.DataFrame(summ).to_csv(OUT + "/midi_summary.csv", index=False)
# ---- Fig 8: variants
V = M["variants"]; ks = sorted(V, key=lambda k: V[k]["rand_vs_default"]); fig, ax = plt.subplots(figsize=(9, 4)); ax.barh(ks, [V[k]["rand_vs_default"] for k in ks], color="#4c78a8"); ax.set_xlim(0.5, 1.0); ax.set_xlabel("mean Rand index vs default partitions (8 days)"); ax.set_title("Sensitivity of the partition to each adjusted parameter")
for i, k in enumerate(ks): ax.text(0.505, i, f"clusters {V[k]['clusters']:.0f} | tornado-cluster coverage {V[k]['tor_cov']:.2f}", va="center", fontsize=6, color="white")
fig.tight_layout(); fig.savefig(FIG + "/fig8_variants.png", bbox_inches="tight"); plt.close(fig); print("figs done")
