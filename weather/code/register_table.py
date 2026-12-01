import json, collections
rows = [json.loads(l) for l in open("/workspace/weather-eco/data/register.jsonl")]
NOTE = {
 "HRRR AWS noaa-hrrr-bdp-pds": ("hrrr.YYYYMMDD/conus/hrrr.tHHz.wrfsfcfFF.grib2(.idx)", "anonymous HTTPS GET of .idx, then byte-range GET per wanted field (206)", "YES - 48 subset files (18Z/21Z/00Z, f00+f01) for 8 days + terrain; STP not carried in file (computed)"),
 "NOMADS HRRR prod (idx byte-range)": ("nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/hrrr.YYYYMMDD/conus/...", ".idx + byte-range GET", "YES (live f00 subset; decode checked, not analysed - no forecast use)"),
 "NOMADS HRRR filter CGI": ("nomads.ncep.noaa.gov/cgi-bin/filter_hrrr_2d.pl?...var_CAPE=on&lev_surface=on", "server-side subset GET", "YES (live; fetched, not analysed)"),
 "NOMADS HRRR prod directory": ("nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/", "GET listing", "PARTIAL - listing page loads (earlier probe returned 0 bytes)"),
 "AWS Open Data noaa-hrrr-bdp-pds (S3 listing)": ("noaa-hrrr-bdp-pds.s3.amazonaws.com/?list-type=2&prefix=...", "S3 ListObjectsV2 GET", "YES - confirms keys exist"),
 "NOAA GSL Rapid Refresh HRRR page": ("rapidrefresh.noaa.gov/hrrr/", "GET page", "YES - model description page only (no data feed; data come from NOMADS/AWS)"),
 "SPC storm reports (live)": ("spc.noaa.gov/climo/reports/{today,yesterday}.csv", "GET csv", "YES but today.csv holds header only (no reports at fetch time); yesterday.csv 1 KB"),
 "SPC daily storm reports archive": ("spc.noaa.gov/climo/reports/YYMMDD_rpts.csv", "GET csv", "YES (681 days in pick_days; 17 of 698 missing)"),
 "SPC WCM tornado database (CSV)": ("spc.noaa.gov/wcm/data/1950-2024_actual_tornadoes.csv", "GET csv", "YES - 71,813 rows, climatology"),
 "SPC SVRGIS/WCM": ("same CSV (first pick_days fetch)", "GET csv", "YES"),
 "SPC SVRGIS tornado tracks (shapefile zip)": ("spc.noaa.gov/gis/svrgis/zipped/1950-2024-torn-aspath.zip", "GET zip", "YES downloaded (4.5 MB); analysis used the CSV start/end points, not the path shapefile"),
 "SPC Day-1 convective outlook archive": ("spc.noaa.gov/products/outlook/archive/YYYY/day1otlk_YYYYMMDD_HHMM_cat.nolyr.geojson", "GET geojson (13Z, 16:30Z, 20Z, 01Z)", "YES - 32/32"),
 "SPC Day-1 outlook (live)": ("spc.noaa.gov/products/outlook/day1otlk_cat.nolyr.geojson", "GET geojson", "YES (1.7 KB; not analysed)"),
 "SPC mesoscale discussions (live index)": ("spc.noaa.gov/products/md/", "GET html", "YES (index only)"),
 "SPC mesoanalysis viewer": ("spc.noaa.gov/exper/mesoanalysis/new/viewsector.php?sector=19", "GET html", "PARTIAL - interactive viewer, no machine-readable data"),
 "SPC mesoanalysis image": ("spc.noaa.gov/exper/mesoanalysis/s19/stor/stor.gif", "GET gif", "PARTIAL - current raster only, no archive, not usable as data"),
 "SPC event archive (images)": ("spc.noaa.gov/exper/archive/event.php?date=YYYYMMDD", "GET html", "PARTIAL - image index; no gridded mesoanalysis values"),
 "IEM Local Storm Reports": ("mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?sts=..&ets=..&fmt=csv", "GET csv", "YES - 8/8 (all report types; filtered to tornado/hail/wind)"),
 "IEM NWS warnings archive (shapefile zip)": ("mesonet.agron.iastate.edu/cgi-bin/request/gis/watchwarn.py?...phenomena=TO|SV&significance=W&fmt=csv", "GET (returns zip with shp+csv, not plain CSV; filter by PHENOM)", "YES - 16/16; parsed with pyshp"),
 "IEM SPC watches archive (shapefile zip)": ("mesonet.agron.iastate.edu/cgi-bin/request/gis/spc_watch.py?...", "GET zip", "YES - 8/8 (incl. watch tornado probabilities)"),
 "IEM AFOS text archive (SPC Day-1 outlook text)": ("mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=SWODY1&...", "GET text", "YES - 8/8"),
 "IEM AFOS text archive (SPC mesoscale discussions)": ("mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=SWOMCD&...", "GET text", "YES - 8/8 (78 MCDs sampled)"),
 "NCEI Storm Events (bulk CSV)": ("ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/StormEvents_details-ftp_v1.0_dYYYY_cYYYYMMDD.csv.gz", "GET listing then gz", "YES - 2020, 2021, 2023-2026 (86.8 MB); wrong guessed filename 404 in recon"),
 "NWS API api.weather.gov alerts (live)": ("api.weather.gov/alerts/active?event=...", "GET json", "YES but 0 active tornado alerts / watches at fetch time"),
 "NWS API api.weather.gov alerts (historical query)": ("api.weather.gov/alerts?start=..&end=..&event=Tornado%20Warning", "GET json", "REACHABLE, EMPTY - HTTP 200 with 0 features for all 8 historical days (API keeps recent alerts only); IEM used instead"),
 "NWS API products": ("api.weather.gov/products/types/SWO", "GET json", "YES (list of recent SPC outlook text products; not analysed)"),
 "Natural Earth / US Census cartographic boundary": ("naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_1_states_provinces_lakes.zip", "GET zip", "YES - basemap only"),
}
g = collections.OrderedDict()
for r in rows:
    s = g.setdefault(r["source"], dict(n=0, ok=0, b=0)); s["n"] += 1; s["ok"] += bool(r["ok"]); s["b"] += r["bytes"] or 0
md = ["| Source | Endpoint | Access | Requests ok/total | MB | Usable? |", "|---|---|---|---|---|---|"]
for k, v in g.items():
    e = NOTE.get(k, ("", "", "")); md.append(f"| {k} | `{e[0]}` | {e[1]} | {v['ok']}/{v['n']} | {v['b']/1e6:.2f} | {e[2]} |")
md.append(""); md.append(f"Total launcher-logged requests: {len(rows)}; HTTP-level failures logged: {sum(1 for r in rows if not r['ok'])}; bytes: {sum(r['bytes'] or 0 for r in rows)/1e6:.0f} MB.")
md.append("Reconnaissance failures before launcher logging: IEM `spc_outlook.py` guess 404; NCEI guessed filename `..._d2024_c20250520.csv.gz` 404 (real names from directory listing); NOMADS directory listing returned 200 with 0 bytes on first probe.")
open("/workspace/weather-eco/data/data_register.md", "w").write("\n".join(md)); print("\n".join(md)[-700:]); print(len(g))
json.dump([dict(source=k, **v, endpoint=NOTE.get(k, ("", "", ""))[0], access=NOTE.get(k, ("", "", ""))[1], usable=NOTE.get(k, ("", "", ""))[2]) for k, v in g.items()], open("/workspace/weather-eco/out/register_table.json", "w"), indent=1)
print([k for k in g if k not in NOTE])
