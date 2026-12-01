import json, pickle, sys, os, collections
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = "/workspace/weather-eco"; A = pickle.load(open(R + "/out/analysis.pkl", "rb")); M = json.load(open(R + "/out/metrics.json")); df = A["env"]; tc = pd.read_csv(R + "/out/tornado_clusters.csv")
sv = pd.read_csv(R + "/data/raw/svrgis_torn_1950_2024.csv"); cnt = sv.groupby("date").size(); T = {}
rows = []
for d, D in A["days"].items():
    day = D["meta"]["day"]; e = df[df.day == d]; t = tc[tc.day == d]
    mx = max((c for o in D["outlook"][:3] for c in o["cats"]), key=lambda c: c["dn"] if False else 0, default=None)
    rows.append(dict(id=d, day=day, role=D["meta"]["role"], svrgis=int(cnt.get(day, 0)) if int(day[:4]) <= 2024 else None, ncei_records=D["tors_total"], lsr_tor=D["lsr_total"]["tor"], lsr_hail=D["lsr_total"]["hail"], lsr_wind=D["lsr_total"]["wind"], tor_warn=D["warn_total"],
                     nodes=D["N0"], stp_ge1=int((e.B1_stp >= 1).sum()), y_rate=round(float(e.y.mean()), 3), H1=int((t.klass_raw == "H1").sum()), H2=int((t.klass_raw == "H2").sum()), H3=int((t.klass_raw == "H3").sum()), tor_clusters=len(t), env_cov=M["tor_env_coverage"][d],
                     steady=sum(s is not None for s in D["steady"]), steady_ticks=float(np.mean([s for s in D["steady"] if s])), p1=M["predicates"]["P1"][d], p4=M["predicates"]["P4"][d], nbd=D["n_by_dom"], ne=D["n_edges"], spc_rhoZ=D["swody1"]["rho_Z"], spc_bits=D["swody1"]["bits"]))
T["days"] = rows
# pop-up samples
pops = [p for d in A["days"] for p in A["days"][d]["pops"]]; by = collections.defaultdict(list)
for p in pops: by[p["type"]].append(p)
T["popup_samples"] = {k: [{kk: vv for kk, vv in v[i].items() if kk in ("day", "tick", "type", "id", "text", "kind", "note", "synthetic", "links", "bits", "rho_Z", "new_seed", "until")} for i in (0, len(v) // 2)] for k, v in by.items()}
T["popup_counts"] = {k: len(v) for k, v in by.items()}; T["popup_synth_flag_all"] = all(p.get("synthetic", True) or p["type"] in ("charge_flip", "seed_perturbation") for p in pops)
mi = pd.read_csv(R + "/out/midi_summary.csv"); T["midi"] = mi.groupby("dom").agg(n=("n", "sum"), vel=("vel_mean", "mean"), cap=("captures", "sum")).round(1).reset_index().to_dict("records")
# EF split of the tornado clusters in STP>=1 vs <1 at nearest block
T["ef_stp"] = {"stp_ge1": tc[tc.stp >= 1].ef.value_counts().to_dict(), "stp_lt1": tc[tc.stp < 1].ef.value_counts().to_dict()}
T["ef2p_h"] = {k: int(((tc.klass_raw == k) & tc.ef.isin(["EF2", "EF3", "EF4", "EF5"])).sum()) for k in ("H1", "H2", "H3")}
T["low_stp_examples"] = tc[tc.stp < 0.3][["day", "id", "ef", "mlcape", "srh1", "shr6", "stp", "klass_raw"]].round(2).head(8).to_dict("records")
T["median_env_tor"] = tc[["mlcape", "srh1", "shr6", "lcl", "stp"]].median().round(2).to_dict(); T["median_env_all_event"] = df[df.day.str.startswith("E")][["mlcape", "srh1", "shr6", "lcl", "B1_stp"]].median().round(2).to_dict()
T["median_env_C"] = df[df.day.str.startswith("C")][["mlcape", "srh1", "shr6", "lcl", "B1_stp"]].median().round(2).to_dict()
T["stp_ge1_by_group"] = {"event": int(((df.B1_stp >= 1) & df.day.str.startswith("E")).sum()), "control": int(((df.B1_stp >= 1) & df.day.str.startswith("C")).sum())}
mc = pd.read_csv(R + "/out/mcd_text.csv"); T["mcd_stats"] = mc.groupby("mentions_tornado")[["bits", "rho_Z", "rho_R", "LZn", "co_tor"]].mean().round(3).reset_index().to_dict("records")
json.dump(T, open(R + "/out/page_tables.json", "w"), indent=1, default=str)
print(pd.DataFrame(rows).drop(columns=["nbd", "ne"]).to_string()); print(T["popup_counts"], T["popup_synth_flag_all"]); print(T["midi"]); print(T["ef_stp"], T["ef2p_h"]); print(T["median_env_tor"], T["median_env_all_event"], T["median_env_C"], T["stp_ge1_by_group"]); print(T["mcd_stats"])
print(json.dumps(T["popup_samples"], default=str)[:1500]); print(rows[3]["nbd"], rows[3]["ne"])
print(T["low_stp_examples"])
