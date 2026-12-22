"""One month of flying-hours wind (17-00 UTC, about 9 am-5 pm) for EVERY public weather station around the San Diego
sites, for choosing the stations that show the free wind. NOAA MADIS mesonet archive (SDG&E, RAWS, HPWREN, CWOP...)
+ Iowa Mesonet for the airports. One row per station and hour: scalar and vector mean wind, highest gust, readings.

    python scripts/live/wind_backfill.py <out dir> YYYY-MM"""
import csv, gzip, io, json, math, os, sys, time, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import numpy as np
import scipy.io

OUT, MONTH = sys.argv[1], sys.argv[2]
S, N, W, E = 32.50, 33.95, -117.62, -116.25
AIRPORTS = "SAN NKX MYF SEE CRQ OKB RNM SDM NRS NZY NFG L18 F70 RIV".split()
UA = {"User-Agent": "sdflyingradar wind station check (github.com/sdflyingradar/radar)"}
MPH = 2.23694
y, m = map(int, MONTH.split("-"))
t0 = datetime(y, m, 1, tzinfo=timezone.utc); t1 = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=timezone.utc)
t1 = min(t1, datetime.now(timezone.utc))
A = defaultdict(list)          # (id, hour) -> [(speed, dir, gust)]
META = {}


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


def text(v, msk):
    return [x.tobytes().decode(errors="ignore").split("\x00")[0].strip() for x in v[:][msk]]


def madis(t):
    raw = get(f"https://madis-data.ncep.noaa.gov/madisPublic1/data/archive/{t:%Y/%m/%d}/LDAD/mesonet/netCDF/{t:%Y%m%d_%H}00.gz")
    if not raw:
        return None
    nc = scipy.io.netcdf_file(io.BytesIO(gzip.decompress(raw)), "r", mmap=False); v = nc.variables
    la, lo = np.array(v["latitude"][:], float), np.array(v["longitude"][:], float)
    k = (la >= S) & (la <= N) & (lo >= W) & (lo <= E)
    f = lambda n: np.array(v[n][:], float)[k]
    out = list(zip(text(v["stationId"], k), text(v["stationName"], k), text(v["dataProvider"], k), la[k], lo[k], f("elevation"),
                   f("observationTime"), f("windSpeed"), f("windDir"), f("windGust")))
    nc.close()
    return out


hours = []
t = t0
while t < t1:
    if t.hour >= 17 or t.hour == 0:
        hours.append(t)
    t += timedelta(hours=1)
missing = 0
with ThreadPoolExecutor(4) as ex:
    for rows in ex.map(madis, hours):
        if rows is None:
            missing += 1; continue
        for sid, nm, pr, la, lo, el, ot, sp, dr, gu in rows:
            if not (0 <= sp < 60):
                continue
            META[sid] = [nm, pr, round(float(la), 4), round(float(lo), 4), round(float(el) * 3.28084) if abs(el) < 5000 else None]
            h = datetime.fromtimestamp(float(ot), timezone.utc).strftime("%Y-%m-%dT%H")
            A[(sid, h)].append((sp * MPH, dr if 0 <= dr <= 360 else None, gu * MPH if 0 <= gu < 80 else None))
for a in AIRPORTS:
    end = t1 + timedelta(days=1)
    txt = get(f"https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={a}&data=drct&data=sknt&data=gust&year1={y}&month1={m}&day1=1"
              f"&year2={end.year}&month2={end.month}&day2={end.day}&tz=Etc/UTC&format=onlycomma&latlon=yes&elev=yes&missing=M&report_type=3&report_type=4")
    num = lambda x: None if x in (None, "", "M") else float(x)
    for r in csv.DictReader(io.StringIO((txt or b"").decode())):
        sp = num(r.get("sknt"))
        if sp is None:
            continue
        d = datetime.strptime(r["valid"], "%Y-%m-%d %H:%M")
        if not (d.hour >= 17 or d.hour == 0) or d.replace(tzinfo=timezone.utc) >= t1:
            continue
        sid = a if len(a) == 4 else "K" + a
        META[sid] = [a, "ASOS", num(r["lat"]), num(r["lon"]), round(num(r["elevation"]) * 3.28084) if num(r.get("elevation")) is not None else None]
        g = num(r.get("gust")); A[(sid, d.strftime("%Y-%m-%dT%H"))].append((sp * 1.15078, num(r["drct"]) if sp > 0 else None, g * 1.15078 if g else None))

os.makedirs(OUT, exist_ok=True)
with gzip.open(os.path.join(OUT, f"wind_{MONTH}.csv.gz"), "wt", newline="") as g:
    w = csv.writer(g); w.writerow(["id", "hour_utc", "mph", "dir", "vmph", "gust", "n"])
    for (sid, h), L in sorted(A.items()):
        d = [(s, x) for s, x, _ in L if x is not None]
        u = sum(s * math.sin(math.radians(x)) for s, x in d) / len(d) if d else 0; v = sum(s * math.cos(math.radians(x)) for s, x in d) / len(d) if d else 0
        gs = [q for *_, q in L if q is not None]
        w.writerow([sid, h, round(sum(s for s, *_ in L) / len(L), 1), round(math.degrees(math.atan2(u, v)) % 360) if d and (u or v) else "",
                    round(math.hypot(u, v), 1), round(max(gs), 1) if gs else "", len(L)])
json.dump(META, open(os.path.join(OUT, f"stations_{MONTH}.json"), "w"))
print(f"{MONTH}: {len(META)} stations, {len(A)} station-hours, {missing}/{len(hours)} hours missing")
