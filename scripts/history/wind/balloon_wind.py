"""A year of Miramar (NKX) 00Z balloon winds (4 pm PST / 5 pm PDT) from the Iowa State archive, in one request: the only
measured free wind by height. Heights in metres, wind in knots."""
import csv, io, json, sys, urllib.request
out = {}
for a, b in (("2026-01-01", "2026-05-01"), ("2026-05-01", "2026-09-01"), ("2026-09-01", "2026-12-25")):
    u = f"https://mesonet.agron.iastate.edu/cgi-bin/request/raob.py?station=KNKX&sts={a}T00:00:00Z&ets={b}T00:00:00Z&dl=1"
    t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "sdflyingradar"}), timeout=600).read().decode()
    print(a, len(t), t[:300].replace("\n", " | "), flush=True)
    for r in csv.DictReader(io.StringIO(t)):
        try:
            v = r["validUTC"]; h, d, s = float(r["height_m"]), float(r["drct"]), float(r["speed_kts"])
        except (KeyError, ValueError):
            continue
        if v[11:13] == "00" and h < 3500:
            out.setdefault(v[:10], []).append([h, d, s])
json.dump({k: sorted(L) for k, L in out.items() if len(L) > 5}, open(sys.argv[1], "w"), separators=(",", ":")); print(len(out), "balloons")
