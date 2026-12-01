| Source | Endpoint | Access | Requests ok/total | MB | Usable? |
|---|---|---|---|---|---|
| SPC SVRGIS/WCM | `same CSV (first pick_days fetch)` | GET csv | 1/1 | 8.01 | YES |
| SPC daily storm reports archive | `spc.noaa.gov/climo/reports/YYMMDD_rpts.csv` | GET csv | 5/5 | 0.39 | YES (681 days in pick_days; 17 of 698 missing) |
| HRRR AWS noaa-hrrr-bdp-pds | `hrrr.YYYYMMDD/conus/hrrr.tHHz.wrfsfcfFF.grib2(.idx)` | anonymous HTTPS GET of .idx, then byte-range GET per wanted field (206) | 266/266 | 435.96 | YES - 48 subset files (18Z/21Z/00Z, f00+f01) for 8 days + terrain; STP not carried in file (computed) |
| SPC Day-1 convective outlook archive | `spc.noaa.gov/products/outlook/archive/YYYY/day1otlk_YYYYMMDD_HHMM_cat.nolyr.geojson` | GET geojson (13Z, 16:30Z, 20Z, 01Z) | 32/32 | 0.26 | YES - 32/32 |
| IEM SPC watches archive (shapefile zip) | `mesonet.agron.iastate.edu/cgi-bin/request/gis/spc_watch.py?...` | GET zip | 8/8 | 0.01 | YES - 8/8 (incl. watch tornado probabilities) |
| IEM AFOS text archive (SPC Day-1 outlook text) | `mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=SWODY1&...` | GET text | 8/8 | 0.23 | YES - 8/8 |
| IEM Local Storm Reports | `mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?sts=..&ets=..&fmt=csv` | GET csv | 8/8 | 2.82 | YES - 8/8 (all report types; filtered to tornado/hail/wind) |
| IEM AFOS text archive (SPC mesoscale discussions) | `mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=SWOMCD&...` | GET text | 8/8 | 0.35 | YES - 8/8 (78 MCDs sampled) |
| NWS API api.weather.gov alerts (historical query) | `api.weather.gov/alerts?start=..&end=..&event=Tornado%20Warning` | GET json | 8/8 | 0.00 | REACHABLE, EMPTY - HTTP 200 with 0 features for all 8 historical days (API keeps recent alerts only); IEM used instead |
| IEM NWS warnings archive (shapefile zip) | `mesonet.agron.iastate.edu/cgi-bin/request/gis/watchwarn.py?...phenomena=TO|SV&significance=W&fmt=csv` | GET (returns zip with shp+csv, not plain CSV; filter by PHENOM) | 16/16 | 38.27 | YES - 16/16; parsed with pyshp |
| NOAA GSL Rapid Refresh HRRR page | `rapidrefresh.noaa.gov/hrrr/` | GET page | 1/1 | 0.03 | YES - model description page only (no data feed; data come from NOMADS/AWS) |
| SPC SVRGIS tornado tracks (shapefile zip) | `spc.noaa.gov/gis/svrgis/zipped/1950-2024-torn-aspath.zip` | GET zip | 1/1 | 4.54 | YES downloaded (4.5 MB); analysis used the CSV start/end points, not the path shapefile |
| SPC storm reports (live) | `spc.noaa.gov/climo/reports/{today,yesterday}.csv` | GET csv | 2/2 | 0.00 | YES but today.csv holds header only (no reports at fetch time); yesterday.csv 1 KB |
| SPC Day-1 outlook (live) | `spc.noaa.gov/products/outlook/day1otlk_cat.nolyr.geojson` | GET geojson | 1/1 | 0.00 | YES (1.7 KB; not analysed) |
| SPC mesoscale discussions (live index) | `spc.noaa.gov/products/md/` | GET html | 1/1 | 0.02 | YES (index only) |
| NWS API api.weather.gov alerts (live) | `api.weather.gov/alerts/active?event=...` | GET json | 2/2 | 0.00 | YES but 0 active tornado alerts / watches at fetch time |
| NWS API products | `api.weather.gov/products/types/SWO` | GET json | 1/1 | 0.03 | YES (list of recent SPC outlook text products; not analysed) |
| SPC mesoanalysis viewer | `spc.noaa.gov/exper/mesoanalysis/new/viewsector.php?sector=19` | GET html | 1/1 | 0.06 | PARTIAL - interactive viewer, no machine-readable data |
| SPC event archive (images) | `spc.noaa.gov/exper/archive/event.php?date=YYYYMMDD` | GET html | 1/1 | 0.00 | PARTIAL - image index; no gridded mesoanalysis values |
| NOMADS HRRR prod directory | `nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/` | GET listing | 1/1 | 0.00 | PARTIAL - listing page loads (earlier probe returned 0 bytes) |
| AWS Open Data noaa-hrrr-bdp-pds (S3 listing) | `noaa-hrrr-bdp-pds.s3.amazonaws.com/?list-type=2&prefix=...` | S3 ListObjectsV2 GET | 1/1 | 0.00 | YES - confirms keys exist |
| SPC mesoanalysis image | `spc.noaa.gov/exper/mesoanalysis/s19/stor/stor.gif` | GET gif | 1/1 | 0.03 | PARTIAL - current raster only, no archive, not usable as data |
| SPC WCM tornado database (CSV) | `spc.noaa.gov/wcm/data/1950-2024_actual_tornadoes.csv` | GET csv | 1/1 | 8.01 | YES - 71,813 rows, climatology |
| NCEI Storm Events (bulk CSV) | `ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/StormEvents_details-ftp_v1.0_dYYYY_cYYYYMMDD.csv.gz` | GET listing then gz | 7/7 | 86.76 | YES - 2020, 2021, 2023-2026 (86.8 MB); wrong guessed filename 404 in recon |
| NOMADS HRRR prod (idx byte-range) | `nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/hrrr.YYYYMMDD/conus/...` | .idx + byte-range GET | 4/4 | 4.06 | YES (live f00 subset; decode checked, not analysed - no forecast use) |
| NOMADS HRRR filter CGI | `nomads.ncep.noaa.gov/cgi-bin/filter_hrrr_2d.pl?...var_CAPE=on&lev_surface=on` | server-side subset GET | 1/1 | 1.46 | YES (live; fetched, not analysed) |
| Natural Earth / US Census cartographic boundary | `naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_1_states_provinces_lakes.zip` | GET zip | 1/1 | 0.92 | YES - basemap only |

Total launcher-logged requests: 388; HTTP-level failures logged: 0; bytes: 592 MB.
Reconnaissance failures before launcher logging: IEM `spc_outlook.py` guess 404; NCEI guessed filename `..._d2024_c20250520.csv.gz` 404 (real names from directory listing); NOMADS directory listing returned 200 with 0 bytes on first probe.