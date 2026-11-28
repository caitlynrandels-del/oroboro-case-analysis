#!/usr/bin/env python3
"""Real topo-bathymetry for the Peterson path trace (t115u). SPECULATIVE path tracing only; no verdict.
Primary DEM: NOAA NCEI CUDEM 1/9 arc-second topobathy tile ncei19_n38x00_w122x50_2022v1 (NAD83 / NAVD88 metres, EPSG:5498), downloaded from the
NOAA Digital Coast S3 bucket. Cross-checks: NOAA NCEI San Francisco Bay DEM (san_francisco_bay_ca_navd88v2, 1/3 arc-second) and USGS 3DEP 1 m bare earth,
both sampled through their public ImageServer getSamples endpoints. Every point is a place a source names; schematic points are labelled as such.
Paths are straight lines / arcs drawn from source descriptions; depth along a path is SAMPLED from the DEM; no currents are computed."""
import json, math, time, urllib.parse, urllib.request
import numpy as np, rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer
D = "/workspace/oroboro-research/state_summary/peterson_pass/"
TIF = D + "topo/ncei19_n38x00_w122x50_2022v1.tif"
CUDEM_URL = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/CA/ncei19_n38x00_w122x50_2022v1.tif"
CUDEM_META = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/ncei_nintharcsec_dem_m8483_met_forHumans.html"
NCEI_IS = "https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer"
USGS_IS = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"
BBOX = (-122.415, 37.855, -122.295, 37.935)            # W S E N
GEO = json.load(open(D + "maps/geo_measurements.json"))["coords"]
TO_UTM = Transformer.from_crs("EPSG:4269", "EPSG:26910", always_xy=True)
BROOKS_C = (-122.3559247, 37.8977520)               # OSM centroid of Brooks Island (Nominatim); earlier maps used the TIGER ring centre (-122.36235, 37.8978), which falls on the tidal spit
BROOKS_TIGER = (-122.36235, 37.8978)
MARINA_WP = [(-122.3170, 37.8676), (-122.3195, 37.8672), (-122.3300, 37.8720)]   # basin -> harbor entrance -> open water; checked as DEM water cells
PI = GEO["point_isabel"]; TIP = GEO["brooks_south_tip"]; MAR = GEO["berkeley_marina"]
def mid(a, b): return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
# id: (lon, lat, label, basis, schematic?)
PTS = {
 "berkeley_marina":   (*MAR, "Berkeley Marina (launch point; Dec 24 parking receipt)", "named in the 2020 opinion; OSM node via Nominatim", False),
 "brooks_centre":     (*BROOKS_C, "Brooks Island (OSM centroid)", "OSM via Nominatim", False),
 "brooks_summit":     (-122.35554012, 37.89640432, "Brooks Island high point (DEM maximum on the island)", "located from the DEM itself", False),
 "brooks_tiger_centre": (*BROOKS_TIGER, "Centre of the TIGER island ring used in the earlier flat maps", "lies on the island's western tidal spit", False),
 "marina_entrance":   (*MARINA_WP[1], "Berkeley Marina harbor entrance (waypoint)", "located from DEM water cells", False),
 "brooks_south_tip":  (*TIP, "Brooks Island southern tip (Cheng's estimate, per opinion)", "TIGER ring, southernmost vertex", False),
 "albany_bulb":       (*GEO["albany_bulb"], "Albany Bulb (Feagin: most probable origin 'around the Albany Bulb')", "OSM via Nominatim", False),
 "point_isabel":      (*PI, "Point Isabel (Laci's remains, Apr 14, 2003)", "OSM centroid of Point Isabel; exact recovery spot not given", False),
 "conner_mark":       (PI[0] + 0.0004, PI[1] + 0.0085, "Conner, Apr 13, 2003: east shore ~1 mile from Brooks Island's tip", "DIRECTION-ONLY mark (precise point not given)", True),
 "cheng_anchor":      (*mid(TIP, MAR), "Cheng: anchored 'between Brooks Island and Berkeley Marina'", "SCHEMATIC midpoint of tip and marina", True),
 "feagin_nw_brooks":  (-122.3704, 37.9018, "Feagin: body from Cheng's point would reach 'northwest of Brooks Island'", "SCHEMATIC point just off the island NW shore (DEM water cell)", True),
 "richmond_marina_bay": (-122.3485436, 37.9127171, "Richmond, Marina Bay yacht harbor (context only; Point Isabel is in Richmond)", "OSM via Nominatim", False),
}
def path_pts(kind, n=60):
    if kind == "boat_route":
        W = [tuple(MAR)] + MARINA_WP + [(TIP[0] + 0.004, TIP[1] - 0.004)]; P = []
        for a, b in zip(W, W[1:]): P += [(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s) for s in np.linspace(0, 1, n // 4, endpoint=False)]
        return P + [W[-1]]
    if kind == "cheng": a = mid(TIP, MAR); b = (PI[0] - 0.003, PI[1] - 0.0045); bend = -0.15
    if kind == "feagin":
        W = [mid(TIP, MAR), (-122.33057, 37.8897), (-122.33165, 37.89602), (-122.3316, 37.90142), (-122.34409, 37.9033), (-122.36, 37.90519), PTS["feagin_nw_brooks"][:2]]; P = []
        for a, b in zip(W, W[1:]): P += [(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s) for s in np.linspace(0, 1, n // 6, endpoint=False)]
        return P + [W[-1]]
    t = np.linspace(0, 1, n); dx, dy = b[0] - a[0], b[1] - a[1]
    return [(a[0] + dx * s - dy * bend * 4 * s * (1 - s) / 2, a[1] + dy * s + dx * bend * 4 * s * (1 - s) / 2) for s in t]
PATHS = {"boat_route": ("Marina to the reported fishing area 'near Brooks Island': marina node -> basin -> harbor entrance -> open water -> 0.5 km off the south tip (waypoints on DEM water cells; no GPS track exists in the sources)", "schematic"),
         "cheng": ("Cheng at trial: anchored between Brooks Island and the marina, migrated to the recovery shore (schematic arc)", "schematic"),
         "feagin": ("Feagin (Exh. 3): embayment flow 'nearly always counter-clockwise'; a body from Cheng's point would reach 'northwest of Brooks Island'. Drawn as a counter-clockwise loop from Cheng's schematic point along the east shore and back west along the Richmond side (waypoints on DEM water cells; Feagin's model output is not reproduced; no vectors)", "schematic")}
def get(url, params):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(url + "?" + urllib.parse.urlencode(params), timeout=60))
        except Exception as e: err = e; time.sleep(2)
    return {"error": str(err)}
def remote(points):
    g = json.dumps({"points": [[p[0], p[1]] for p in points], "spatialReference": {"wkid": 4269}})
    usgs = get(USGS_IS + "/getSamples", dict(geometry=g, geometryType="esriGeometryMultipoint", returnFirstValueOnly="true", f="json"))
    ncei = get(NCEI_IS + "/getSamples", dict(geometry=g, geometryType="esriGeometryMultipoint", returnFirstValueOnly="true", f="json",
               mosaicRule=json.dumps({"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": [175]})))
    def vals(r): return {s["locationId"]: (float(s["value"]) if s.get("value") not in (None, "NoData", "") else None, s.get("resolution")) for s in r.get("samples", [])} if "samples" in r else {"error": r.get("error")}
    return vals(usgs), vals(ncei)
def main():
    src = rasterio.open(TIF); win = from_bounds(*BBOX, transform=src.transform).round_offsets().round_lengths()
    Z = src.read(1, window=win).astype(float); Z[Z <= -9000] = np.nan; tr = src.window_transform(win)
    res = src.res; lat_m = res[1] * 110574; lon_m = res[0] * 111320 * math.cos(math.radians(37.9))
    def sample(lon, lat, r=2):
        c, rr = ~tr * (lon, lat); c, rr = int(math.floor(c)), int(math.floor(rr))
        v = Z[rr, c]; blk = Z[max(rr - r, 0): rr + r + 1, max(c - r, 0): c + r + 1]
        return float(v), float(np.nanmin(blk)), float(np.nanmax(blk))
    out = dict(dem=dict(name="NOAA NCEI CUDEM 1/9 arc-second topobathy tile ncei19_n38x00_w122x50_2022v1", url=CUDEM_URL, meta=CUDEM_META,
                        crs=str(src.crs), vertical="NAVD88 metres (positive up; negative = below NAVD88)", res_deg=list(res), res_m=[round(lon_m, 2), round(lat_m, 2)],
                        tile_bounds=list(src.bounds), subset_bbox=list(BBOX), subset_shape=list(Z.shape), zmin=float(np.nanmin(Z)), zmax=float(np.nanmax(Z)),
                        tiff_datetime=src.tags().get("TIFFTAG_DATETIME")),
               crosscheck=dict(ncei_sfbay="NOAA NCEI San Francisco Bay DEM, san_francisco_bay_ca_navd88v2 (1/3 arc-second, ~10 m), via " + NCEI_IS + "/getSamples, lockRaster 175",
                               usgs_3dep="USGS 3DEP bare-earth dynamic service (best available, 1 m here), via " + USGS_IS + "/getSamples"))
    ids = list(PTS); u, n = remote([PTS[k] for k in ids]); out["points"] = {}
    for i, k in enumerate(ids):
        lon, lat, lab, basis, sch = PTS[k]; v, lo, hi = sample(lon, lat); E, N = TO_UTM.transform(lon, lat)
        out["points"][k] = dict(lon=lon, lat=lat, utm_e=round(E, 1), utm_n=round(N, 1), label=lab, basis=basis, schematic=sch,
                                cudem_m=round(v, 2), cudem_5x5_min=round(lo, 2), cudem_5x5_max=round(hi, 2),
                                ncei_sfbay_m=(u if False else None), usgs_3dep_m=None)
        if isinstance(n, dict) and i in n: out["points"][k]["ncei_sfbay_m"] = n[i][0]
        if isinstance(u, dict) and i in u: out["points"][k]["usgs_3dep_m"] = u[i][0]; out["points"][k]["usgs_res_m"] = u[i][1]
    out["remote_errors"] = dict(usgs=u.get("error") if isinstance(u, dict) else None, ncei=n.get("error") if isinstance(n, dict) else None)
    # fishing area ring 'near Brooks Island': stats of the DEM in a 400 m band around the island shoreline (schematic band, sampled)
    yy, xx = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; LON = tr.c + (xx + 0.5) * tr.a; LAT = tr.f + (yy + 0.5) * tr.e
    dkm = np.hypot((LON - BROOKS_C[0]) * 111.32 * math.cos(math.radians(37.9)), (LAT - BROOKS_C[1]) * 110.57)
    band = (dkm > 0.9) & (dkm < 1.6) & (Z < 0)
    out["fishing_band"] = dict(desc="schematic band 0.9-1.6 km from the island centre, water cells only (the opinion says only 'near ... Brooks Island')",
                               n_cells=int(band.sum()), median_m=float(np.nanmedian(Z[band])), p10_m=float(np.nanpercentile(Z[band], 10)), p90_m=float(np.nanpercentile(Z[band], 90)), min_m=float(np.nanmin(Z[band])))
    out["paths"] = {}
    for k, (lab, kind) in PATHS.items():
        P = path_pts(k); z = [sample(*p, r=0)[0] for p in P]; xy = [TO_UTM.transform(*p) for p in P]
        dist = np.concatenate([[0], np.cumsum(np.hypot(np.diff([a for a, b in xy]), np.diff([b for a, b in xy])))]) / 1000
        out["paths"][k] = dict(label=lab, kind=kind, lonlat=P, z=z, dist_km=list(dist), length_km=float(dist[-1]), zmin=float(np.nanmin(z)), zmax=float(np.nanmax(z)), zmedian=float(np.nanmedian(z)))
    json.dump(out, open(D + "topo/topo_samples.json", "w"), indent=1)
    np.save(D + "topo/cudem_subset.npy", Z[::8, ::8].astype(np.float32)); json.dump(dict(transform=list(tr)[:6], step=8), open(D + "topo/cudem_subset_meta.json", "w"))
    for k, p in out["points"].items(): print(k, p["cudem_m"], (p["cudem_5x5_min"], p["cudem_5x5_max"]), "ncei", p["ncei_sfbay_m"], "3dep", p["usgs_3dep_m"], p.get("usgs_res_m"))
    print(out["dem"]["res_m"], out["dem"]["subset_shape"], out["fishing_band"]); [print(k, round(v["length_km"], 2), round(v["zmin"], 2), round(v["zmedian"], 2), round(v["zmax"], 2)) for k, v in out["paths"].items()]; print(out["remote_errors"])
if __name__ == "__main__": main()
