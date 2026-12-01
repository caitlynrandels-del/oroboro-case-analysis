"""Figures for the everyday weather layer (v2). Writes figs/v2/*.png"""
import sys, os, json, pickle, zipfile, io
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import shapefile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = "/workspace/weather-eco"; OUT = R + "/out/v2"; FIG = R + "/figs/v2"; os.makedirs(FIG, exist_ok=True)
M = json.load(open(R + "/code/wx_manifest.json")); WIN = {w["id"]: w for w in M["windows"]}; EVENTS = ["E1", "E2", "E3", "E4", "E5", "E6"]; NONEV = [w for w in WIN if w not in EVENTS]; SPRING = ["O03", "O04", "O05", "O06", "C2"]
DM = json.load(open(OUT + "/data_metrics.json")); TM = json.load(open(OUT + "/tank_metrics.json")); S = pd.read_pickle(OUT + "/station_days.pkl")
z = zipfile.ZipFile(R + "/data/raw/basemap/ne_50m_admin_1_states_provinces_lakes.zip"); nm = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
sr = shapefile.Reader(shp=io.BytesIO(z.read(nm + ".shp")), dbf=io.BytesIO(z.read(nm + ".dbf"))); STATES = []
for sh in sr.shapes():
    pts = np.array(sh.points); parts = list(sh.parts) + [len(pts)]
    for a, b in zip(parts[:-1], parts[1:]): STATES.append(pts[a:b])
RC = {"plains": "#1f77b4", "midwest": "#2ca02c", "southeast": "#d62728"}
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.25})
# fig 1: stations map + window calendar
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1.15, 1]))
a = ax[0]; [a.plot(p[:, 0], p[:, 1], color="0.7", lw=0.5) for p in STATES]
sts = S.drop_duplicates("st")
for r in sts.itertuples(): a.scatter(r.lon, r.lat, c=RC[r.region], s=40, zorder=3); a.annotate(r.st, (r.lon, r.lat), xytext=(3, 3), textcoords="offset points", fontsize=7)
from build_wx_data import WFO_LL
for o, (lo, la) in WFO_LL.items(): a.scatter(lo, la, marker="^", c="k", s=28, zorder=3); a.annotate(o, (lo, la), xytext=(3, -9), textcoords="offset points", fontsize=7, color="0.3")
a.set_xlim(-104, -78); a.set_ylim(28, 47.5); a.set_title("23 ASOS/GHCN stations (circles, by region) and 8 AFD offices (triangles)"); a.set_xlabel("longitude"); a.set_ylabel("latitude"); a.set_aspect(1.25)
b = ax[1]; colr = {"event": "#d62728", "control": "#9467bd", "ordinary": "#1f77b4", "recent": "#2ca02c"}
for w, v in WIN.items():
    c0 = pd.Timestamp(v["centre"]); b.scatter(c0.dayofyear, c0.year, c=colr[v["role"]], s=60); b.annotate(w, (c0.dayofyear, c0.year), xytext=(4, 3), textcoords="offset points", fontsize=7)
b.set_xticks([1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]); b.set_xticklabels(list("JFMAMJJASOND")); b.set_yticks(range(2020, 2027)); b.set_xlabel("month of centre day D"); b.set_ylabel("year"); b.set_title("21 windows (9 days each, D-7..D+1); red event, purple control, blue ordinary, green recent", fontsize=8)
a.set_title("23 stations (circles, by region), 8 AFD offices (triangles)", fontsize=9)
fig.tight_layout(); fig.savefig(FIG + "/v2_fig1_stations_windows.png", dpi=150); plt.close(fig)
# fig 2: precursors
ks = list(range(-7, 2)); ws = {}
aff = {w: DM["affected_list"].get(w) for w in EVENTS}; S["diur"] = S.asos_tmax - S.asos_tmin
def series(w, f, rel):
    s = S[S.win == w]; s = s[s.st.isin(aff[w])] if w in EVENTS else s; t = s.groupby("k")[f].mean(); return (t - t.loc[-7:-5].mean()) if rel else t
panels = [("tmax_z", False, "Tmax anomaly (sigma, vs 1991-2020 normal)"), ("td_aft", True, "18Z-00Z dewpoint minus D-7..D-5 mean (C)"), ("slp_aft", True, "18Z-00Z sea-level pressure minus D-7..D-5 mean (hPa)"), ("t_aft", True, "18Z-00Z temperature minus D-7..D-5 mean (C)"), ("diur", False, "daily range ASOS max-min (C)")]
fig, axs = plt.subplots(1, 5, figsize=(17, 3.6))
for ax_, (f, rel, ti) in zip(axs, panels):
    for w in EVENTS: ax_.plot(ks, series(w, f, rel).reindex(ks).values, color="#d62728", lw=0.7, alpha=0.4)
    ev = np.array([series(w, f, rel).reindex(ks).values for w in EVENTS]); no = np.array([series(w, f, rel).reindex(ks).values for w in NONEV]); sp = np.array([series(w, f, rel).reindex(ks).values for w in SPRING])
    ax_.plot(ks, np.nanmean(ev, 0), color="#d62728", lw=2.2, label="event mean (6)"); m = np.nanmean(no, 0); se = np.nanstd(no, 0, ddof=1) / np.sqrt(len(no)); ax_.plot(ks, m, color="#1f77b4", lw=2, label="non-event mean (15)"); ax_.fill_between(ks, m - 2 * se, m + 2 * se, color="#1f77b4", alpha=0.2)
    ax_.plot(ks, np.nanmean(sp, 0), color="#ff7f0e", lw=1.5, ls="--", label="spring non-event (5)"); ax_.set_title(ti, fontsize=8); ax_.set_xlabel("day relative to D"); ax_.axvline(0, color="k", lw=0.6)
axs[0].legend(fontsize=7, loc="upper left"); fig.tight_layout(); fig.savefig(FIG + "/v2_fig2_precursors.png", dpi=150); plt.close(fig)
# fig 3: discrimination + next-day skill
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
D = DM["discrimination"]; names = [("gust0", "max gust at D"), ("dslp_1_0", "pressure change D-1 to D"), ("dslp_3_0", "pressure change D-3 to D"), ("dtd_3_0", "dewpoint gain D-3 to D"), ("tz0", "Tmax anomaly at D"), ("diur0", "daily range at D"), ("td0", "dewpoint at D"), ("dt_3_0", "temp gain D-3 to D"), ("combined_LOO_tz0_td0_dtd", "combined (leave-one-out)"), ("season_only_MarJun", "season only (Mar-Jun)")]
a = ax[0]; vals = [D[k]["auc"] for k, _ in names]; cols = ["#7f7f7f" if k.startswith("season") else "#1f77b4" for k, _ in names]; a.barh(range(len(names)), vals, color=cols); a.set_yticks(range(len(names))); a.set_yticklabels([n for _, n in names], fontsize=8); a.invert_yaxis(); a.axvline(0.5, color="k", lw=0.8); a.set_xlim(0.4, 1.02)
for i, (k, _) in enumerate(names): a.text(vals[i] + 0.005, i, f"p={D[k]['p_perm']:.3f}", va="center", fontsize=7)
a.set_xlabel("AUC, 6 event vs 15 non-event windows (day-D features)"); a.set_title("Window discrimination (exploratory; grey = season-only baseline)", fontsize=9)
b = ax[1]; N = TM["nextday"]; cs = [("clim", "climatology", 0.0, None), ("pers", "persistence", N["pers"]["skill"], N["pers"]["ci90"]), ("nbr", "neighbour mean (250 km)", N["nbr"]["skill"], N["nbr"]["ci90"]), ("tank", "tank patch mean", N["tank"]["skill"], N["tank"]["ci90"]), ("tank_null", "tank, permuted attributes", N["tank_null"]["skill"], N["tank_null"]["ci90"])]
b.bar(range(len(cs)), [c[2] for c in cs], color=["#7f7f7f", "#1f77b4", "#2ca02c", "#d62728", "#ff9896"])
for i, c in enumerate(cs):
    if c[3]: b.errorbar(i, c[2], yerr=[[c[2] - c[3][0]], [c[3][1] - c[2]]], color="k", capsize=3)
b.set_xticks(range(len(cs))); b.set_xticklabels([c[1] for c in cs], rotation=20, fontsize=8); b.set_ylabel("MSE skill vs climatology"); b.set_title(f"Next-day Tmax anomaly (n={N['n_common_rows']} station-days; 90% bootstrap over windows)", fontsize=9)
fig.tight_layout(); fig.savefig(FIG + "/v2_fig3_skill.png", dpi=150); plt.close(fig)
# fig 4: seasonal clusters
from scipy.cluster.hierarchy import dendrogram
L = pickle.load(open(OUT + "/linkage.pkl", "rb")); F = pd.read_pickle(OUT + "/window_features.pkl"); SR = pd.read_pickle(OUT + "/season_tank.pkl").set_index("win")
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2), gridspec_kw=dict(width_ratios=[1.1, 1, 1]))
lbl = [f"{w} ({WIN[w]['centre'][:7]})" for w in F.index]; dendrogram(L, labels=lbl, orientation="left", ax=ax[0], leaf_font_size=7); ax[0].set_title("Ward clusters of windows", fontsize=8)
c = {"event": "#d62728", "control": "#9467bd", "ordinary": "#1f77b4", "recent": "#2ca02c"}
a = ax[1]
for w, r in F.iterrows(): a.scatter(r.td, r.t, c=c[WIN[w]["role"]], s=45); a.annotate(w, (r.td, r.t), fontsize=7, xytext=(3, 2), textcoords="offset points")
a.set_xlabel("mean 18Z-00Z dewpoint (C)"); a.set_ylabel("mean 18Z-00Z temperature (C)"); a.set_title("Windows in dewpoint-temperature space (colour = role)", fontsize=8)
a = ax[2]
for w, r in SR.iterrows(): a.scatter(r.month, r.n_patches, c=c[r.role], s=45); a.annotate(w, (r.month, r.n_patches), fontsize=7, xytext=(3, 2), textcoords="offset points")
a.set_xlabel("month of centre day"); a.set_ylabel("tank patches among 207 station-day nodes"); a.set_title("Tank patch count by month (default, mean of seeds)", fontsize=8)
fig.tight_layout(); fig.savefig(FIG + "/v2_fig4_seasons.png", dpi=150); plt.close(fig)
# fig 5: cross-source
S["daily"] = S.ghcn_tmax.fillna(S.ncei_tmax); fig, ax = plt.subplots(1, 4, figsize=(16, 3.8))
d = S.dropna(subset=["daily", "asos_tmax"]); ax[0].scatter(d.daily, d.asos_tmax, s=3, alpha=0.4); ax[0].plot([-20, 40], [-20, 40], "k", lw=0.6); ax[0].set_xlabel("GHCN-pds / NCEI API TMAX (C)"); ax[0].set_ylabel("ASOS 12Z-12Z max (C)"); ax[0].set_title("Daily max: two definitions of 'day'", fontsize=8)
d = S.dropna(subset=["cli_tmax_c", "daily"]); ax[1].scatter(d.cli_tmax_c, d.daily, s=3, alpha=0.4); ax[1].plot([-20, 40], [-20, 40], "k", lw=0.6); ax[1].set_xlabel("NWS CLI max (C)"); ax[1].set_ylabel("GHCN/NCEI TMAX (C)"); ax[1].set_title("CLI vs GHCN/NCEI (same underlying reports)", fontsize=8)
for ax_, (a_, b_, t_) in zip(ax[2:], [("hrrr_t2_f", "asos18_t_f", "2 m T (F)"), ("hrrr_mslp", "asos18_slp", "MSLP (hPa)")]):
    d = S.dropna(subset=[a_, b_]); ax_.scatter(d[b_], d[a_], s=6, alpha=0.5); lo, hi = d[[a_, b_]].min().min(), d[[a_, b_]].max().max(); ax_.plot([lo, hi], [lo, hi], "k", lw=0.6); ax_.set_xlabel("ASOS 18Z mean"); ax_.set_ylabel("HRRR f00 18Z"); ax_.set_title("HRRR vs ASOS: " + t_, fontsize=8)
fig.tight_layout(); fig.savefig(FIG + "/v2_fig5_crosssource.png", dpi=150); plt.close(fig)
# fig 6: tank predicates
fig, ax = plt.subplots(1, 3, figsize=(14, 3.8)); V1 = TM["V1"]["by_win"]; V2 = TM["V2"]["by_win"]; V3 = pd.DataFrame(TM["V3"]["by_win"]).T; V4 = pd.DataFrame(TM["V4"]["by_win"]).T
a = ax[0]; a.bar(range(len(V1)), list(V1.values()), color="#1f77b4"); a.axhline(0.9, color="k", ls="--", lw=0.8); a.set_xticks(range(len(V1))); a.set_xticklabels(list(V1.keys()), rotation=90, fontsize=7); a.set_ylim(0.8, 1.0); a.set_title("V1 seed stability (Rand, threshold 0.90)", fontsize=9)
a = ax[1]; w_ = list(V2.keys()); x = np.arange(len(w_)); a.bar(x - 0.2, [V2[w]["mixed_vs_everyday"] for w in w_], 0.4, label="mixed vs everyday", color="#d62728"); a.bar(x + 0.2, [V2[w]["within_everyday"] for w in w_], 0.4, label="within everyday seeds", color="#7f7f7f"); a.axhline(0.8, color="k", ls="--", lw=0.8); a.set_xticks(x); a.set_xticklabels(w_, fontsize=8); a.set_ylim(0.8, 1.0); a.legend(fontsize=7); a.set_title("V2 does the severe layer reorganise everyday patches?", fontsize=9)
a = ax[2]; cols = [("real", "tank (real)"), ("null", "tank null (permuted nov)"), ("perm", "label permutation"), ("kmeans", "k-means lon/lat/day")]; a.boxplot([V3[c].astype(float).dropna().values for c, _ in cols], tick_labels=[n for _, n in cols]); a.tick_params(axis="x", labelrotation=15, labelsize=7); a.set_ylabel("adjusted eta-squared of Tmax anomaly on patches"); a.set_title("V3 patches vs geography (21 windows)", fontsize=9)
fig.tight_layout(); fig.savefig(FIG + "/v2_fig6_tank_predicates.png", dpi=150); plt.close(fig); print("figs done")
