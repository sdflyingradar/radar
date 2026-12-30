#!/usr/bin/env python3
"""One day's wind readings of a station, 10 am - 6 pm SAN DIEGO time, mph: python3 wind_day.py HF004@2026-12-29 ...
(the weather service keeps about a week). wind_live_check.py calls it for ids with an @date."""
import json
import sys
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Los_Angeles")


def day(sid, d):
    a, b = (datetime.fromisoformat(f"{d}T{h}:00").replace(tzinfo=TZ).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ") for h in ("10:00", "18:00"))
    u = f"https://api.weather.gov/stations/{sid}/observations?start={a}&end={b}&limit=500"
    r = urllib.request.Request(u, headers={"User-Agent": "sdflyingradar (github.com/sdflyingradar/radar)", "Accept": "application/geo+json"})
    out = []
    for f in json.load(urllib.request.urlopen(r, timeout=60))["features"]:
        p = f["properties"]
        v = lambda k: (p.get(k) or {}).get("value")
        t = datetime.fromisoformat(p["timestamp"]).astimezone(TZ)
        s, g, w, rn = v("windSpeed"), v("windGust"), v("windDirection"), v("precipitationLastHour")
        out.append((t, f"{t:%H:%M}={'-' if w is None else round(w)}/{'-' if s is None else round(s * .621371)}" + (f"g{round(g * .621371)}" if g else "") + (f" rain{rn}" if rn else "")
                    + (f" [{p.get('textDescription')}]" if any(x in (p.get("textDescription") or "") for x in ("Rain", "Shower", "Drizzle", "Thunder")) else "")))
    return " ".join(x for _, x in sorted(out))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        s, d = a.split("@")
        try:
            print("DAY", s, d, "local:", day(s, d))
        except Exception as e:  # noqa: BLE001
            print("DAY", s, d, "failed", e)
