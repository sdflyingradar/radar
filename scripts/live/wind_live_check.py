"""Which of these stations can the page read live from api.weather.gov, and does the reading carry wind?
    python scripts/live/wind_live_check.py ID ID ..."""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone


def one(s):
    for k in range(2):
        try:
            q = urllib.request.Request(f"https://api.weather.gov/stations/{s}/observations?limit=14", headers={
                "User-Agent": "sdflyingradar wind station check (github.com/sdflyingradar/radar)", "Accept": "application/geo+json"})
            with urllib.request.urlopen(q, timeout=30) as r:
                F = json.load(r)["features"]
            P = [f["properties"] for f in F]; W = [p for p in P if (p.get("windSpeed") or {}).get("value") is not None]
            if not P:
                return s, "empty"
            age = lambda p: round((datetime.now(timezone.utc) - datetime.fromisoformat(p["timestamp"])).total_seconds() / 60)
            step = age(P[-1]) - age(P[0])
            mph = lambda p, k: None if (p.get(k) or {}).get("value") is None else round(p[k]["value"] * .621371)
            print("RAW (UTC)", s, " ".join(f"{p['timestamp'][11:16]}={mph(p, 'windSpeed')}g{mph(p, 'windGust')}" for p in P))
            return s, "ok" if W else "no wind", age(W[0]) if W else None, round(step / max(1, len(P) - 1)), len(W), sum((p.get("windGust") or {}).get("value") is not None for p in P)
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__} {str(e)[:50]}"; time.sleep(3)
    return s, err


with ThreadPoolExecutor(5) as ex:
    for r in ex.map(one, sys.argv[1:]):
        print("LIVE", *r)
