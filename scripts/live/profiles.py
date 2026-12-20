"""Aircraft temperature profiles (MADIS ACARS/AMDAR ascents and descents, public archive, ~2 days delayed) at the
airports around our sites, the daytime check for the lapse stations: what the air actually did, hour by hour,
not just at balloon time. Writes <out>/profiles/YYYY-MM-DD.json (UTC day):
[{"ap": "SAN", "t": "2026-12-05T20:14Z", "dir": 1 (up) / -1 (down), "lev": [[alt_m MSL, t_c, wdir, wkt], ...]}]
(up to 4,500 m). Usage: profiles.py <out> [YYYY-MM-DD ...]; with no dates, the days 2-4 days ago not yet saved."""
import gzip, io, json, os, sys, time, urllib.request
from datetime import datetime, timedelta, timezone

import netCDF4
import numpy as np

AIRPORTS = {"SAN", "NKX", "NZY", "CRQ", "SNA", "LGB", "LAX", "BUR", "ONT", "PSP", "SBA", "OXR", "SBD", "TRM"}
TOP_M = 4500
BASE = "https://madis-data.ncep.noaa.gov/madisPublic1/data/archive/{y}/{m}/{d}/point/acarsProfiles/netcdf/{ymd}_{h:02d}00.gz"
OUT = sys.argv[1] if len(sys.argv) > 1 else "rec"


def txt(row):
    return bytes(np.ma.filled(row, b" ")).decode(errors="ignore").strip("\x00 ")


def fetch(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sdflyingradar"}), timeout=90) as r:
                return gzip.decompress(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 + 5 * k)
    return None


def day(dstr):
    y, m, d = dstr.split("-")
    out, seen = [], set()
    for h in range(24):
        raw = fetch(BASE.format(y=y, m=m, d=d, ymd=f"{y}{m}{d}", h=h))
        if not raw:
            continue
        ds = netCDF4.Dataset("mem", memory=raw)
        V = ds.variables
        aps = [txt(r) for r in V["profileAirport"][:]]
        for i, ap in enumerate(aps):
            ap = ap[1:] if len(ap) == 4 and ap.startswith("K") else ap
            if ap not in AIRPORTS:
                continue
            n = int(V["nLevels"][i])
            alt = np.ma.filled(V["altitude"][i, :n].astype(float), np.nan)
            tk = np.ma.filled(V["temperature"][i, :n].astype(float), np.nan)
            wd = np.ma.filled(V["windDir"][i, :n].astype(float), np.nan) if "windDir" in V else np.full(n, np.nan)
            ws = np.ma.filled(V["windSpeed"][i, :n].astype(float), np.nan) if "windSpeed" in V else np.full(n, np.nan)
            lev = sorted(([round(float(a)), round(float(t) - 273.15, 2),
                          None if np.isnan(w) else round(float(w)), None if np.isnan(s) else round(float(s) * 1.944, 1)]
                         for a, t, w, s in zip(alt, tk, wd, ws) if not np.isnan(a) and not np.isnan(t) and a <= TOP_M), key=lambda L: L[0])
            if len(lev) < 5:
                continue
            t = datetime.fromtimestamp(float(V["profileTime"][i]), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
            key = (ap, t, int(V["profileType"][i]))
            if key in seen:
                continue
            seen.add(key)
            out.append({"ap": ap, "t": t, "dir": int(V["profileType"][i]), "lev": lev})
        ds.close()
    return sorted(out, key=lambda p: p["t"])


os.makedirs(os.path.join(OUT, "profiles"), exist_ok=True)
today = datetime.now(timezone.utc).date()
# MADIS fills a day in over several days, so a day saved early is partial: look again at days 2-8 ago until a saved
# day covers 20+ UTC hours, and never replace a saved day with a smaller one.
dates = sys.argv[2:] or [str(today - timedelta(days=k)) for k in range(8, 1, -1)]


def hours(ps):
    return len({p["t"][11:13] for p in ps})


for dstr in dates:
    fn = os.path.join(OUT, "profiles", f"{dstr}.json")
    old = json.load(open(fn)) if os.path.exists(fn) else []
    if old and hours(old) >= 20 and not sys.argv[2:]:
        continue
    ps = day(dstr)
    if len(ps) > len(old):
        json.dump(ps, open(fn, "w"), separators=(",", ":"))
    by = {}
    for p in ps:
        by[p["ap"]] = by.get(p["ap"], 0) + 1
    print(dstr, len(ps), "profiles over", hours(ps), "UTC hours (saved before:", len(old), ")", by)
