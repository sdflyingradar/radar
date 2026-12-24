"""A year of Miramar (NKX) 00Z balloon winds (4 pm PST / 5 pm PDT) from the Iowa State archive: the only measured free wind by height."""
import json, sys, time, urllib.request
from datetime import date, timedelta
out, d, end = {}, date(2026, 1, 1), date(2026, 12, 21)
while d <= end:
    k = d.strftime("%Y%m%d")
    for _ in range(2):
        try:
            u = f"https://mesonet.agron.iastate.edu/json/raob.py?ts={k}0000&station=KNKX"
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "sdflyingradar"}), timeout=25) as r:
                p = (json.loads(r.read()).get("profiles") or [{}])[0].get("profile", [])
            L = [[x["hght"], x["drct"], x["sknt"]] for x in p if None not in (x.get("hght"), x.get("drct"), x.get("sknt")) and x["hght"] < 3500]
            if L:
                out[d.isoformat()] = sorted(L)
            break
        except Exception as e:  # noqa: BLE001
            print(k, repr(e)[:80], flush=True); time.sleep(3)
    time.sleep(0.4); d += timedelta(days=1)
json.dump(out, open(sys.argv[1], "w"), separators=(",", ":")); print(len(out), "balloons")
