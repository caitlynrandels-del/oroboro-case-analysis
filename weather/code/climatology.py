"""SVRGIS/WCM 1950-2024 tornado climatology: monthly, hourly (local), spatial density; where the study days sit. Output out/clim.json + arrays."""
import json, numpy as np, pandas as pd, pickle
R = "/workspace/weather-eco"; d = pd.read_csv(R + "/data/raw/svrgis_torn_1950_2024.csv")
d = d[(d.slat != 0) & (d.slon != 0)]; per = d[d.yr.between(2000, 2024)]
C = dict(n_total=int(len(pd.read_csv(R + "/data/raw/svrgis_torn_1950_2024.csv"))), n_2000_2024=int(len(per)))
C["month_all"] = per.groupby("mo").size().to_dict(); C["month_ef2p"] = per[per.mag >= 2].groupby("mo").size().to_dict()
hr = pd.to_datetime(per.time, format="%H:%M:%S").dt.hour; C["hour_all"] = hr.value_counts().sort_index().to_dict(); C["hour_ef2p"] = hr[per.mag >= 2].value_counts().sort_index().to_dict()
dd = per.groupby("date").size(); C["days_ge_20"] = int((dd >= 20).sum()); C["days_ge_50"] = int((dd >= 50).sum()); C["n_days"] = int(len(dd)); C["pct_of_days_with_any"] = float(len(dd) / (25 * 365.25))
C["top_days"] = dd.sort_values(ascending=False).head(10).to_dict()
H, xe, ye = np.histogram2d(per[per.mag >= 1].slon, per[per.mag >= 1].slat, bins=[np.arange(-125, -66, 1.0), np.arange(24, 51, 1.0)]); C["hist_ef1p_2000_2024"] = H.tolist()
C["lat_ef1p"] = dict(median=float(per[per.mag >= 1].slat.median())); C["by_mag"] = per.mag.value_counts().sort_index().to_dict()
json.dump(C, open(R + "/out/clim.json", "w"), default=str); print({k: C[k] for k in ("n_total", "n_2000_2024", "days_ge_20", "days_ge_50", "n_days")}, list(C["top_days"].items())[:4])
