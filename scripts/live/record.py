"""Record the lapse-page stations' latest readings (NWS, no key) once an hour, so we can learn which stations are
useful and which are off (sun-heated, shaded, badly sited): later compared with their height band's median and
with the Miramar balloon near balloon time. Appends to <out>/obs/YYYY-MM-DD.csv (UTC day), one row per new
reading: id, time (UTC), t_c, wind_mph, dir_deg, gust_mph."""
import csv, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

OUT = sys.argv[1] if len(sys.argv) > 1 else "rec"
ST = json.load(open(os.path.join(os.path.dirname(__file__), "stations.json")))
UA = {"User-Agent": "sdflyingradar lapse recorder (github.com/sdflyingradar/radar)", "Accept": "application/geo+json"}


def latest(sid):
    for k in range(3):
        try:
            req = urllib.request.Request(f"https://api.weather.gov/stations/{sid}/observations/latest", headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                p = json.loads(r.read())["properties"]
            v = lambda key: (p.get(key) or {}).get("value")
            t = v("temperature")
            if t is None:      # a special report without temperature: the newest of the last few with one
                req = urllib.request.Request(f"https://api.weather.gov/stations/{sid}/observations?limit=6", headers=UA)
                with urllib.request.urlopen(req, timeout=30) as r:
                    for f in json.loads(r.read()).get("features", []):
                        if (f["properties"].get("temperature") or {}).get("value") is not None:
                            p = f["properties"]; break
                t = v("temperature")
            if t is None or not p.get("timestamp"):
                return None
            kmh = lambda x: None if x is None else round(x / 1.609, 1)
            return [sid, p["timestamp"][:19] + "Z", round(t, 2), kmh(v("windSpeed")), v("windDirection"), kmh(v("windGust"))]
        except Exception:  # noqa: BLE001
            time.sleep(2 + 3 * k)
    return None


with ThreadPoolExecutor(8) as ex:
    rows = [r for r in ex.map(latest, ST) if r]
os.makedirs(os.path.join(OUT, "obs"), exist_ok=True)
by_day = {}
for r in rows:
    by_day.setdefault(r[1][:10], []).append(r)
new = 0
for day, rs in by_day.items():
    fn = os.path.join(OUT, "obs", f"{day}.csv")
    seen = set()
    if os.path.exists(fn):
        with open(fn) as f:
            seen = {(x[0], x[1]) for x in csv.reader(f) if x and x[0] != "id"}
    with open(fn, "a", newline="") as f:
        w = csv.writer(f)
        if not seen and os.path.getsize(fn) == 0:
            w.writerow(["id", "time", "t_c", "wind_mph", "dir_deg", "gust_mph"])
        for r in rs:
            if (r[0], r[1]) not in seen:
                w.writerow(r); new += 1
print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%MZ}: {len(rows)} of {len(ST)} stations answered, {new} new readings")
