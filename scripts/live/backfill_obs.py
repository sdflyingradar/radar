"""Backfill the lapse stations' readings for one month from public archives into <rec>/obs/YYYY-MM-DD.csv (UTC day),
one reading per station per UTC hour (the one closest to :20, like the hourly recorder), never replacing a
recorded row. NOAA MADIS public mesonet archive (hourly netCDF) for the mesonet stations; Iowa Mesonet ASOS
archive for the airports (K...).

    python scripts/live/backfill_obs.py <rec> YYYY-MM"""
import csv, gzip, io, json, os, sys, tempfile, time, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import threading

import numpy as np
import scipy.io

HERE = os.path.dirname(os.path.abspath(__file__))
REC, MONTH = sys.argv[1], sys.argv[2]
ST = json.load(open(os.path.join(HERE, "stations.json")))
IDS = set(ST)
UA = {"User-Agent": "sdflyingradar lapse backfill (github.com/sdflyingradar/radar)"}
y, m = map(int, MONTH.split("-"))
t0 = datetime(y, m, 1, tzinfo=timezone.utc)
t1 = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=timezone.utc)
LOCK = threading.Lock()
best = {}    # (id, 'YYYY-MM-DDTHH') -> (|min-20|, time, t_c)


def keep(sid, t, tc):
    key = (sid, t.strftime("%Y-%m-%dT%H")); d = abs(t.minute - 20)
    if key not in best or d < best[key][0]:
        best[key] = (d, t.strftime("%Y-%m-%dT%H:%M:%SZ"), round(tc, 2))


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:  # noqa: BLE001
            pass
        time.sleep(5 * (k + 1))
    return None


def madis(t):
    raw = get(f"https://madis-data.ncep.noaa.gov/madisPublic1/data/archive/{t:%Y/%m/%d}/LDAD/mesonet/netCDF/{t:%Y%m%d_%H}00.gz")
    if not raw:
        return []
    with LOCK:     # the files are netCDF3; read one at a time
        nc = scipy.io.netcdf_file(io.BytesIO(gzip.decompress(raw)), "r", mmap=False)
        ids = np.array([x.tobytes().decode(errors="ignore").strip("\x00 ") for x in nc.variables["stationId"][:]])
        msk = np.isin(ids, list(IDS))
        T = np.array(nc.variables["temperature"][:], dtype=float)[msk]
        ot = np.array(nc.variables["observationTime"][:], dtype=float)[msk]
        nc.close()
    return [(i, datetime.fromtimestamp(float(o), timezone.utc), float(x) - 273.15) for i, o, x in zip(ids[msk], ot, T)
            if np.isfinite(x) and np.isfinite(o) and 180 < x < 340]


hours = [t0 + timedelta(hours=i) for i in range(int((t1 - t0).total_seconds() // 3600))]
n_missing = 0
with ThreadPoolExecutor(6) as ex:
    for rows in ex.map(madis, hours):
        if not rows:
            n_missing += 1
        for sid, t, tc in rows:
            if t0 <= t < t1:
                keep(sid, t, tc)
for sid in [s for s in IDS if s.startswith("K") and len(s) == 4]:
    end = t1 - timedelta(days=1)
    u = (f"https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={sid[1:]}&data=tmpc&year1={t0.year}&month1={t0.month}&day1=1"
         f"&year2={end.year}&month2={end.month}&day2={end.day}&tz=Etc/UTC&format=onlycomma&latlon=no&missing=M&report_type=3&report_type=4")
    txt = get(u)
    for r in csv.DictReader(io.StringIO((txt or b"").decode())):
        if r.get("tmpc") not in (None, "", "M"):
            keep(sid, datetime.strptime(r["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc), float(r["tmpc"]))

by_day = defaultdict(list)
for (sid, hk), (_, tm, tc) in best.items():
    by_day[hk[:10]].append([sid, tm, tc, "", "", ""])
os.makedirs(os.path.join(REC, "obs"), exist_ok=True)
added = 0
for day, rows in sorted(by_day.items()):
    fn = os.path.join(REC, "obs", f"{day}.csv")
    old, have = [], set()
    if os.path.exists(fn):
        old = list(csv.reader(open(fn)))[1:]
        have = {(r[0], r[1][:13]) for r in old}
    new = [r for r in rows if (r[0], r[1][:13]) not in have]
    with open(fn, "w", newline="") as g:
        w = csv.writer(g); w.writerow(["id", "time", "t_c", "wind_mph", "dir_deg", "gust_mph"])
        w.writerows(sorted(old + [[str(x) for x in r] for r in new], key=lambda r: (r[1], r[0])))
    added += len(new)
print(f"{MONTH}: {len(by_day)} days, {added} rows added, {len({k[0] for k in best})} stations, {n_missing} hours missing from MADIS")
