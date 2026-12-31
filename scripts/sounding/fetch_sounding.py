"""Fetch the latest NKX (San Diego) radiosonde and save it as text.

Tries the University of Wyoming (TEXT:LIST), then Iowa Mesonet CSV, then SPC.
Writes data/sounding/nkx_latest.txt and an archive copy per launch.
Standard library only.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request
from zoneinfo import ZoneInfo

STN, WMO = "NKX", "72293"
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sounding")
UA = {"User-Agent": "socal-flying-radar sounding fetch (github actions)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def cycles(now):
    """Latest two 00Z/12Z launches whose data should be posted (>= 70 min old)."""
    t = now - dt.timedelta(minutes=70)
    c = t.replace(hour=12 if t.hour >= 12 else 0, minute=0, second=0, microsecond=0)
    return [c, c - dt.timedelta(hours=12)]


def from_uwyo(c):
    url = ("https://weather.uwyo.edu/wsgi/sounding?datetime="
           f"{c:%Y-%m-%d}%20{c:%H}:00:00&id={WMO}&type=TEXT:LIST&src=UNKNOWN")
    raw = get(url)
    text = html.unescape(re.sub(r"<[^>]+>", "", raw))
    if "HGHT" not in text or "TEMP" not in text:
        raise ValueError("no table")
    if "Observations at" not in text:
        text = f"{WMO} {STN} San Diego Observations at {c:%H}Z {c:%d %b %Y}\n" + text
    return text, url


def from_iem(c):
    url = ("https://mesonet.agron.iastate.edu/cgi-bin/request/raob.py?"
           f"station=K{STN}&sts={c:%Y-%m-%dT%H}:00Z&ets={c:%Y-%m-%dT%H}:59Z")
    text = get(url)
    if text.count("\n") < 10:
        raise ValueError("empty")
    return text, url


def from_spc(c):
    url = f"https://www.spc.noaa.gov/exper/soundings/{c:%y%m%d%H}_OBS/{STN}.txt"
    text = get(url)
    if "%RAW%" not in text:
        raise ValueError("no RAW block")
    return text, url


def count_levels(text):
    return sum(1 for L in text.splitlines() if re.match(r"\s*-?\d", L))


def main():
    now = dt.datetime.now(dt.timezone.utc)
    os.makedirs(OUT, exist_ok=True)
    for c in cycles(now):
        for fn in (from_uwyo, from_iem, from_spc):
            try:
                text, url = fn(c)
                if count_levels(text) < 10:
                    raise ValueError("too few levels")
            except Exception as e:  # noqa: BLE001
                print(f"{fn.__name__} {c:%Y-%m-%d %HZ}: {e}")
                continue
            header = f"# source: {url}\n# fetched: {now:%Y-%m-%dT%H:%MZ}\n"
            for name in ("nkx_latest.txt", f"nkx_{c:%Y%m%d_%H}Z.txt"):
                with open(os.path.join(OUT, name), "w") as f:
                    f.write(header + text)
            print(f"saved {c:%Y-%m-%d %HZ} from {fn.__name__}")
            # the balloon's own track (positions in the high-resolution data), so the path map shows this flight
            try:
                csv = get(f"https://weather.uwyo.edu/wsgi/sounding?datetime={c:%Y-%m-%d}%20{c:%H}:00:00&id={WMO}&type=TEXT:CSV&src=UNKNOWN")
                head = csv.strip().splitlines()[0].lower() if csv.strip() else ""
                if "lat" in head and "lon" in head:
                    os.makedirs(os.path.join(OUT, "stations"), exist_ok=True)
                    with open(os.path.join(OUT, "stations", "NKX_track.csv"), "w") as f:
                        f.write(csv)
                    print("saved the balloon track")
            except Exception as e:  # noqa: BLE001
                print(f"no balloon track ({str(e)[:80]})")
            return 0
    # no new San Diego balloon (sometimes one isn't flown or posted): keep the last one and carry on, so the
    # nearby balloons and the forecast high still update
    print("no new sounding found: keeping the last one")
    return 0


# ---------- forecast surface high (for the highlighted thermal + confidence band) ----------
LAT, LON = 32.85, -117.12          # NKX / MCAS Miramar
TZ = "America/Los_Angeles"
ENS = {"GFS ens": ["gfs025", "gfs_seamless"], "ECMWF ens": ["ecmwf_ifs025"], "ICON ens": ["icon_global", "icon_seamless"]}
DET = {"HRRR": ["ncep_hrrr_conus", "gfs_hrrr"]}


def om(base, model, lat=None, lon=None):
    return (f"{base}?latitude={lat or LAT}&longitude={lon or LON}&hourly=temperature_2m&models={model}"
            f"&temperature_unit=fahrenheit&timezone={TZ.replace('/', '%2F')}&forecast_days=3&past_days=7")


def day_max(hourly, day):
    """Afternoon (10:00-17:00 local) maximum of every temperature_2m series in an Open-Meteo reply."""
    times = hourly.get("time", [])
    idx = [i for i, t in enumerate(times) if t.startswith(day) and 10 <= int(t[11:13]) <= 17]
    out = []
    for k, v in hourly.items():
        if not k.startswith("temperature_2m"):
            continue
        vals = [v[i] for i in idx if i < len(v) and v[i] is not None]
        if len(vals) >= 5:
            out.append(max(vals))
    return out


def pct(xs, q):
    xs = sorted(xs)
    i = (len(xs) - 1) * q
    lo, hi = int(i), min(int(i) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def flight_day(stn):
    """The afternoon a balloon speaks for: a morning flight (12Z) its own day, an evening one (00Z) the next.
    None when the flight can't be read."""
    try:
        with open(os.path.join(OUT, f"{stn}_latest.json")) as f:
            m = re.search(r"(\d\d)00Z_(\d+)_([A-Za-z]{3})_(\d{4})", json.load(f).get("title", ""))
        t = dt.datetime.strptime(f"{m[2]} {m[3]} {m[4]} {m[1]}", "%d %b %Y %H").replace(tzinfo=dt.timezone.utc)
        loc = t.astimezone(ZoneInfo(TZ))
        return loc.date() + dt.timedelta(days=1) if loc.hour >= 12 else loc.date()
    except Exception:  # noqa: BLE001
        return None


def fetch_surface_forecast(lat=LAT, lon=LON, fname="surface_forecast.json", stn="nkx"):
    # the high for the day of the balloon shown (an old balloon gets its own day's high, not today's)
    now = dt.datetime.now(ZoneInfo(TZ))
    day = flight_day(stn) or (now.date() if now.hour < 14 else now.date() + dt.timedelta(days=1))
    d = day.isoformat()
    # a past day's high no longer changes: fetch it once, and not at all beyond the 7 past days the source serves
    if day < now.date():
        try:
            with open(os.path.join(OUT, fname)) as f:
                have = json.load(f).get("day") == d
        except Exception:  # noqa: BLE001
            have = False
        if have or (now.date() - day).days > 7:
            print(f"forecast {stn}: old balloon ({d}), nothing to fetch")
            return 0
    members, models, hrrr = [], [], None
    for name, ids in ENS.items():
        for mid in ids:
            try:
                h = json.loads(get(om("https://ensemble-api.open-meteo.com/v1/ensemble", mid, lat, lon)))["hourly"]
                m = day_max(h, d)
                if m:
                    members += m
                    models.append(f"{name} ({len(m)})")
                    break
            except Exception as e:  # noqa: BLE001
                print(f"forecast {name} {mid}: {e}")
    for name, ids in DET.items():
        for mid in ids:
            try:
                m = day_max(json.loads(get(om("https://api.open-meteo.com/v1/forecast", mid, lat, lon)))["hourly"], d)
                if m:
                    hrrr = round(m[0], 1)
                    break
            except Exception as e:  # noqa: BLE001
                print(f"forecast {name} {mid}: {e}")
    if len(members) < 5:
        print("forecast: not enough ensemble members")
        stale = os.path.join(OUT, fname)
        try:   # never show yesterday's "tomorrow" as today's forecast
            with open(stale) as f:
                if json.load(f).get("day") != d:
                    os.remove(stale)
                    print("forecast: removed stale forecast for another day")
        except Exception:  # noqa: BLE001
            pass
        return 1
    out = {"day": d, "label": "today" if day == now.date() else "tomorrow" if day == now.date() + dt.timedelta(days=1)
           else day.strftime("%b %-d"),
           "median_f": round(pct(members, 0.5), 1), "p10_f": round(pct(members, 0.1), 1),
           "p90_f": round(pct(members, 0.9), 1), "hrrr_f": hrrr, "members": len(members),
           "models": models, "lat": lat, "lon": lon, "window": "10:00-17:00 local",
           "source": "https://open-meteo.com/en/docs/ensemble-api",
           "fetched": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
    with open(os.path.join(OUT, fname), "w") as f:
        json.dump(out, f, indent=2)
    print("forecast:", out)
    return 0


def highs():
    """The forecast high for the day of each balloon shown. Runs after the new balloons are in and rendered
    (flight_day reads the rendered title), else a new flight would get the previous flight's day."""
    for la, lo, fn, st in ((LAT, LON, "surface_forecast.json", "nkx"),
                           (34.90, -117.92, "surface_forecast_edw.json", "edw"), (34.75, -120.57, "surface_forecast_vbg.json", "vbg"),
                           (32.87, -114.33, "surface_forecast_yum.json", "yum"), (36.05, -115.18, "surface_forecast_vef.json", "vef")):
        try:
            fetch_surface_forecast(la, lo, fn, st)
        except Exception as e:  # noqa: BLE001  (the forecast is optional)
            print(fn, "failed:", e)


if __name__ == "__main__":
    if "--highs" in sys.argv:
        highs()
        sys.exit(0)
    rc = main()
    # when we last looked, found or not: the watchdog reads this, so a balloon that never flew isn't retried all day
    with open(os.path.join(OUT, "checked.json"), "w") as f:
        json.dump({"fetched": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}, f)
    sys.exit(rc)
