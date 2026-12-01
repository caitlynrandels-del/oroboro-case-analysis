"""Fetch every non-HRRR endpoint for the study days and register each attempt (data/register.jsonl). See data register in the Page."""
import sys, os, json, re, datetime as dt, gzip
sys.path.insert(0, os.path.dirname(__file__)); import launcher as L
from concurrent.futures import ThreadPoolExecutor
R = L.ROOT; RAW = R + "/data/raw"
DAYS = json.load(open(R + "/code/study_days.json"))
IEM = "https://mesonet.agron.iastate.edu"
def tasks():
    T = []
    for e in DAYS:
        d = dt.date.fromisoformat(e["day"]); d1 = d + dt.timedelta(days=1); tag = e["day"].replace("-", "")
        w = dict(year1=d.year, month1=d.month, day1=d.day, hour1=12, minute1=0, year2=d1.year, month2=d1.month, day2=d1.day, hour2=12, minute2=0)
        q = "&".join(f"{k}={v}" for k, v in w.items())
        T.append(dict(url=f"{IEM}/cgi-bin/request/gis/lsr.py?sts={d:%Y-%m-%d}T12:00Z&ets={d1:%Y-%m-%d}T12:00Z&fmt=csv", dest=f"{RAW}/iem_lsr/{tag}.csv", source="IEM Local Storm Reports", purpose=f"{e['id']} LSRs (all types) 12Z-12Z"))
        for ph in ("TO", "SV"):
            T.append(dict(url=f"{IEM}/cgi-bin/request/gis/watchwarn.py?{q}&phenomena={ph}&significance=W&fmt=csv", dest=f"{RAW}/iem_warn/{tag}_{ph}.zip", source="IEM NWS warnings archive (shapefile zip)", purpose=f"{e['id']} {ph} warning polygons"))
        T.append(dict(url=f"{IEM}/cgi-bin/request/gis/spc_watch.py?{q}&fmt=csv", dest=f"{RAW}/iem_watch/{tag}.zip", source="IEM SPC watches archive (shapefile zip)", purpose=f"{e['id']} SPC watch polygons"))
        for dd, hhmm in ((d, "1300"), (d, "1630"), (d, "2000"), (d1, "0100")):
            T.append(dict(url=f"https://www.spc.noaa.gov/products/outlook/archive/{dd.year}/day1otlk_{dd:%Y%m%d}_{hhmm}_cat.nolyr.geojson", dest=f"{RAW}/spc_outlook/{tag}_{dd:%Y%m%d}_{hhmm}.geojson", source="SPC Day-1 convective outlook archive", purpose=f"{e['id']} categorical outlook {dd:%Y%m%d} {hhmm}Z"))
        T.append(dict(url=f"{IEM}/cgi-bin/afos/retrieve.py?pil=SWODY1&sdate={d:%Y-%m-%d}T00:00Z&edate={d1:%Y-%m-%d}T12:00Z&limit=10&fmt=text", dest=f"{RAW}/spc_text/{tag}_SWODY1.txt", source="IEM AFOS text archive (SPC Day-1 outlook text)", purpose=f"{e['id']} Day-1 outlook discussion text"))
        T.append(dict(url=f"{IEM}/cgi-bin/afos/retrieve.py?pil=SWOMCD&sdate={d:%Y-%m-%d}T12:00Z&edate={d1:%Y-%m-%d}T12:00Z&limit=40&fmt=text", dest=f"{RAW}/spc_text/{tag}_SWOMCD.txt", source="IEM AFOS text archive (SPC mesoscale discussions)", purpose=f"{e['id']} mesoscale discussion text"))
        if d.year <= 2024: T.append(dict(url=f"https://www.spc.noaa.gov/climo/reports/{d:%y%m%d}_rpts.csv", dest=f"{RAW}/spc_daily/{d:%y%m%d}_rpts.csv", source="SPC daily storm reports archive", purpose=f"{e['id']} daily filtered reports"))
        T.append(dict(url=f"https://api.weather.gov/alerts?start={d:%Y-%m-%d}T12:00:00Z&end={d1:%Y-%m-%d}T12:00:00Z&event=Tornado%20Warning&limit=500", dest=f"{RAW}/nws_api/{tag}_hist_alerts.json", source="NWS API api.weather.gov alerts (historical query)", purpose=f"{e['id']} historical tornado warnings via API (retention test)"))
    # one-off endpoints
    T += [
     dict(url="https://rapidrefresh.noaa.gov/hrrr/", dest=f"{RAW}/misc/rapidrefresh_hrrr.html", source="NOAA GSL Rapid Refresh HRRR page", purpose="key source page (model description, links to data)"),
     dict(url="https://www.spc.noaa.gov/gis/svrgis/zipped/1950-2024-torn-aspath.zip", dest=f"{RAW}/svrgis/1950-2024-torn-aspath.zip", source="SPC SVRGIS tornado tracks (shapefile zip)", purpose="historical tornado tracks 1950-2024 (path lines)"),
     dict(url="https://www.spc.noaa.gov/wcm/data/1950-2024_actual_tornadoes.csv", dest=f"{RAW}/svrgis_torn_1950_2024.csv", source="SPC WCM tornado database (CSV)", purpose="historical tornado records 1950-2024 (climatology)"),
     dict(url="https://www.spc.noaa.gov/climo/reports/today.csv", dest=f"{RAW}/live/spc_today.csv", source="SPC storm reports (live)", purpose="today's filtered reports"),
     dict(url="https://www.spc.noaa.gov/climo/reports/yesterday.csv", dest=f"{RAW}/live/spc_yesterday.csv", source="SPC storm reports (live)", purpose="yesterday's filtered reports"),
     dict(url="https://www.spc.noaa.gov/products/outlook/day1otlk_cat.nolyr.geojson", dest=f"{RAW}/live/spc_day1_current.geojson", source="SPC Day-1 outlook (live)", purpose="current categorical outlook polygons"),
     dict(url="https://www.spc.noaa.gov/products/md/", dest=f"{RAW}/live/spc_md_index.html", source="SPC mesoscale discussions (live index)", purpose="current MD index"),
     dict(url="https://api.weather.gov/alerts/active?event=Tornado%20Warning", dest=f"{RAW}/live/nws_active_tor.json", source="NWS API api.weather.gov alerts (live)", purpose="active tornado warnings now"),
     dict(url="https://api.weather.gov/alerts/active?event=Severe%20Thunderstorm%20Warning,Tornado%20Watch,Severe%20Thunderstorm%20Watch", dest=f"{RAW}/live/nws_active_other.json", source="NWS API api.weather.gov alerts (live)", purpose="active severe warnings/watches now"),
     dict(url="https://api.weather.gov/products/types/SWO", dest=f"{RAW}/live/nws_products_swo.json", source="NWS API products", purpose="list of recent SPC convective outlook text products"),
     dict(url="https://www.spc.noaa.gov/exper/mesoanalysis/new/viewsector.php?sector=19", dest=f"{RAW}/misc/spc_mesoanalysis_sector19.html", source="SPC mesoanalysis viewer", purpose="mesoanalysis accessibility check (page)"),
     dict(url="https://www.spc.noaa.gov/exper/mesoanalysis/s19/stor/stor.gif", dest=f"{RAW}/misc/spc_meso_stor.gif", source="SPC mesoanalysis image", purpose="mesoanalysis STP image (current only, raster)"),
     dict(url="https://www.spc.noaa.gov/exper/archive/event.php?date=20240426", dest=f"{RAW}/misc/spc_event_archive_20240426.html", source="SPC event archive (images)", purpose="archived mesoanalysis availability check"),
     dict(url="https://nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/", dest=f"{RAW}/misc/nomads_hrrr_dirlist.html", source="NOMADS HRRR prod directory", purpose="directory listing check"),
     dict(url="https://noaa-hrrr-bdp-pds.s3.amazonaws.com/?list-type=2&prefix=hrrr.20260417/conus/hrrr.t18z.wrfsfc&max-keys=5", dest=f"{RAW}/misc/aws_hrrr_listing.xml", source="AWS Open Data noaa-hrrr-bdp-pds (S3 listing)", purpose="bucket listing check"),
    ]
    return T
def run(t):
    b = L.fetch(t["url"], t["dest"], t["purpose"], t["source"], retries=1, timeout=90)
    return t["url"][:110], None if b is None else len(b)
if __name__ == "__main__":
    T = tasks()
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(run, T): print(r, flush=True)
