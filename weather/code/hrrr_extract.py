"""Decode HRRR subset GRIB2 -> per-day coarse (BLK x BLK gridpoint) block features. Fixed-layer STP computed here [ADAPTATION: HRRR files carry no STP]."""
import sys, os, json, datetime as dt, numpy as np, pygrib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLK = 10  # 10 x 3 km = ~30 km blocks (configurable)
def fld(g, short, tol=None, bot=None, top=None, lev=None):
    g.seek(0)
    for m in g:
        if m.shortName != short: continue
        if tol and m.typeOfLevel != tol: continue
        if bot is not None and m.bottomLevel != bot: continue
        if top is not None and m.topLevel != top: continue
        if lev is not None and m.level != lev: continue
        return np.ma.filled(m.values, np.nan).astype("f4"), m
    raise KeyError((short, tol, bot, top, lev))
def stp_fixed(mlcape, lcl_agl, srh1, shr6, mlcin):
    """Thompson et al. (2003) fixed-layer STP with the usual bounds."""
    c = mlcape / 1500.0
    l = np.clip((2000.0 - lcl_agl) / 1000.0, 0, 1); l = np.where(lcl_agl > 2000, 0, np.where(lcl_agl < 1000, 1, l))
    s = srh1 / 150.0
    sh = np.where(shr6 < 12.5, 0, np.where(shr6 > 30, 1.5, shr6 / 20.0))
    ci = np.where(mlcin > -50, 1.0, np.where(mlcin < -200, 0.0, (200.0 + mlcin) / 150.0))
    return np.maximum(c * l * s * sh * ci, 0) * (mlcape > 0)
_terr = None
def terrain():
    global _terr
    if _terr is None:
        g = pygrib.open(R + "/data/raw/hrrr/terrain_hgt_surface.grib2"); m = g[1]
        _terr = np.ma.filled(m.values, np.nan).astype("f4")
    return _terr
def blockify(a, how):
    ny, nx = a.shape; ny2, nx2 = ny // BLK * BLK, nx // BLK * BLK
    b = a[:ny2, :nx2].reshape(ny2 // BLK, BLK, nx2 // BLK, BLK)
    with np.errstate(all="ignore"):
        return (np.nanmax if how == "max" else np.nanmean)(b, axis=(1, 3))
def decode(ymd, hh):
    f0 = pygrib.open(f"{R}/data/raw/hrrr/{ymd}_t{hh}z_f00.grib2"); f1 = pygrib.open(f"{R}/data/raw/hrrr/{ymd}_t{hh}z_f01.grib2")
    out = {}
    out["mlcape"], m = fld(f0, "cape", "pressureFromGroundLayer"); out["mlcin"], _ = fld(f0, "cin", "pressureFromGroundLayer")
    out["sbcape"], _ = fld(f0, "cape", "surface"); out["sbcin"], _ = fld(f0, "cin", "surface")
    lcl_msl, _ = fld(f0, "gh", "adiabaticCondensation"); out["lcl_agl"] = np.clip(lcl_msl - terrain(), 0, None)
    out["srh3"], _ = fld(f0, "hlcy", "heightAboveGroundLayer", top=3000); out["srh1"], _ = fld(f0, "hlcy", "heightAboveGroundLayer", top=1000)
    u6, _ = fld(f0, "vucsh", "heightAboveGroundLayer", bot=6000); v6, _ = fld(f0, "vvcsh", "heightAboveGroundLayer", bot=6000)
    u1, _ = fld(f0, "vucsh", "heightAboveGroundLayer", bot=1000); v1, _ = fld(f0, "vvcsh", "heightAboveGroundLayer", bot=1000)
    out["shr6"] = np.hypot(u6, v6); out["shr1"] = np.hypot(u1, v1)  # [ADAPTATION] labelled s^-1 but magnitudes are m/s-like layer differences
    out["refc"], _ = fld(f0, "refc")
    f1.seek(0)
    for m in f1:
        if m.typeOfLevel == "heightAboveGroundLayer":
            out["uh25" if m.bottomLevel == 2000 else "uh02"] = np.ma.filled(m.values, np.nan).astype("f4")
    out["stp"] = stp_fixed(out["mlcape"], out["lcl_agl"], out["srh1"], out["shr6"], out["mlcin"])
    lats, lons = m.latlons()
    return out, lats.astype("f4"), lons.astype("f4") - np.where(lons > 180, 360, 0).astype("f4")
if __name__ == "__main__":
    o, la, lo = decode("20240426", "21")
    for k, v in o.items(): print(k, v.shape, np.nanmin(v), np.nanpercentile(v, 50), np.nanpercentile(v, 99), np.nanmax(v))
    g = pygrib.open(f"{R}/data/raw/hrrr/20240426_t21z_f01.grib2")
    for m in g: print(m.shortName, m.typeOfLevel, m.level, m.bottomLevel, m.topLevel)
