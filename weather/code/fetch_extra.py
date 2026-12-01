import sys, os, re, json, datetime as dt
sys.path.insert(0, os.path.dirname(__file__)); import launcher as L
R = L.ROOT; RAW = R + "/data/raw"
# NCEI Storm Events: newest 'c' file per year
base = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
lst = L.fetch(base, RAW + "/misc/ncei_stormevents_listing.html", "directory listing of Storm Events bulk CSVs", "NCEI Storm Events (bulk CSV)").decode()
for yr in (2020, 2021, 2023, 2024, 2025, 2026):
    names = sorted(set(re.findall(rf"StormEvents_details-ftp_v1\.0_d{yr}_c\d+\.csv\.gz", lst)))
    if not names: L.log(dict(source="NCEI Storm Events (bulk CSV)", url=base + f"(d{yr})", purpose=f"details file for {yr}", ok=False, status=None, bytes=0, secs=0, type=None, error="no file in listing", saved=None)); continue
    L.fetch(base + names[-1], RAW + f"/ncei/{names[-1]}", f"Storm Events details {yr} (episode/event narratives, EF, coordinates)", "NCEI Storm Events (bulk CSV)", timeout=180)
# HRRR terrain (static) from AWS
L.idx_subset("https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.20240426/conus/hrrr.t18z.wrfsfcf00.grib2", [("HGT", "surface")], RAW + "/hrrr/terrain_hgt_surface.grib2", "HRRR AWS noaa-hrrr-bdp-pds", "terrain height (HGT:surface) for LCL AGL")
# NOMADS live: newest available cycle today (or yesterday) via idx byte-range on the NOMADS prod tree, and via the filter CGI
now = dt.datetime.utcnow(); done = False
for back in range(0, 30):
    t = now - dt.timedelta(hours=back); ymd, hh = t.strftime("%Y%m%d"), t.strftime("%H")
    u = f"https://nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/hrrr.{ymd}/conus/hrrr.t{hh}z.wrfsfcf00.grib2"
    sel = L.idx_subset(u, [("CAPE", "surface"), ("CIN", "surface"), ("HLCY", "3000-0 m"), ("HLCY", "1000-0 m"), ("REFC", "entire atmosphere")], RAW + f"/live/nomads_hrrr_{ymd}_t{hh}z_f00.grib2", "NOMADS HRRR prod (idx byte-range)", f"live HRRR f00 {ymd} {hh}Z subset")
    if sel: print("NOMADS cycle", ymd, hh, len(sel)); done = True; break
fu = f"https://nomads.ncep.noaa.gov/cgi-bin/filter_hrrr_2d.pl?dir=%2Fhrrr.{ymd}%2Fconus&file=hrrr.t{hh}z.wrfsfcf00.grib2&var_CAPE=on&var_HLCY=on&lev_surface=on&lev_3000-0_m_above_ground=on"
L.fetch(fu, RAW + f"/live/nomads_filter_{ymd}_t{hh}z.grib2", "NOMADS GRIB filter CGI (server-side subset) CAPE+HLCY", "NOMADS HRRR filter CGI")
