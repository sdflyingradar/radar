"""Measure flights from IGC files for the flights-vs-radar comparison: which site, which local day, how high near
the site (per hour), how far, how long, and the thermal climbs.

Tuning is about the SITE: the height that counts is the highest point within 10 km of launch (MSL, GPS altitude);
distance is kept to describe big days, not to judge the site forecast.

    python scripts/history/flights.py out.json <folder or .igc> [...]

Rules
- site: the nearest launch (sites.json, and the launches of multi-launch sites) within 5 km of the first good fix (Fuzz and Crestline-side launches count with their site)
- local day: from the takeoff time in San Diego time (IGC dates are UTC, so an evening flight can be on the next UTC day)
- bad fixes (0,0 or jumps faster than 300 km/h) are dropped
- climbs: altitude on a 20 s grid; a climb is a run of 40 s or more above 0.3 m/s
- duplicates (the same flight from two sources): same day and site, best height within 100 ft and distance within 1 km
- only 2021 and later"""
import json, math, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FT = 3.28084


def launches():
    out = []
    for s in json.loads((ROOT / "sites.json").read_text())["sites"]:
        if s.get("lat") is not None:
            out.append((s["id"], s["name"], s["lat"], s["lon"], s.get("launch_ft"), s.get("kind")))
        for l in s.get("launches") or []:
            out.append((s["id"], l.get("name") or s["name"], l["lat"], l["lon"], l.get("launch_ft", s.get("launch_ft")), s.get("kind")))
    return out


def km(a, b, c, d):
    p = math.pi / 180
    x = (d - b) * p * math.cos((a + c) / 2 * p); y = (c - a) * p
    return 6371 * math.hypot(x, y)


def pac(t):
    y = t.year
    m = datetime(y, 3, 8, 10, tzinfo=timezone.utc); m += timedelta(days=(6 - m.weekday()) % 7)
    n = datetime(y, 11, 1, 9, tzinfo=timezone.utc); n += timedelta(days=(6 - n.weekday()) % 7)
    return t + timedelta(hours=-7 if m <= t < n else -8)


def parse(path):
    day = None; fixes = []
    for raw in open(path, "rb"):
        l = raw.decode("latin-1").strip()
        if l.startswith("HFDTE"):
            digits = "".join(ch for ch in l.split(":")[-1].split(",")[0] if ch.isdigit()) if ":" in l else "".join(ch for ch in l[5:] if ch.isdigit())
            if len(digits) >= 6:
                dd, mm, yy = int(digits[0:2]), int(digits[2:4]), int(digits[4:6])
                try:
                    day = datetime(2000 + yy, mm, dd, tzinfo=timezone.utc)
                except ValueError:
                    pass
        elif l.startswith("B") and len(l) >= 35 and day is not None:
            try:
                hh, mi, ss = int(l[1:3]), int(l[3:5]), int(l[5:7])
                lat = int(l[7:9]) + int(l[9:14]) / 60000; lat = -lat if l[14] == "S" else lat
                lon = int(l[15:18]) + int(l[18:23]) / 60000; lon = -lon if l[23] == "W" else lon
                pa, ga = int(l[25:30]), int(l[30:35])
            except ValueError:
                continue
            if abs(lat) < 1 and abs(lon) < 1:
                continue
            t = day + timedelta(hours=hh, minutes=mi, seconds=ss)
            if fixes and t < fixes[-1][0] - timedelta(hours=1):
                t += timedelta(days=1)                 # the log ran past midnight UTC
            fixes.append((t, lat, lon, ga if ga > 0 else pa))
    # drop jumps (> 300 km/h)
    good = []
    for f in fixes:
        if good:
            dt = (f[0] - good[-1][0]).total_seconds()
            if dt <= 0 or km(good[-1][1], good[-1][2], f[1], f[2]) / (dt / 3600) > 300:
                continue
        good.append(f)
    return good


def measure(path, L):
    fx = parse(path)
    if len(fx) < 30:
        return None
    t0, la0, lo0 = fx[0][0], fx[0][1], fx[0][2]
    if t0.year < 2021:
        return None
    best = min(L, key=lambda s: km(la0, lo0, s[2], s[3]))
    if km(la0, lo0, best[2], best[3]) > 5:
        return None
    sid, lname, sla, slo, lft, kind = best
    loc = pac(t0)
    near = [(pac(t).hour, a * FT) for t, la, lo, a in fx if km(sla, slo, la, lo) <= 10]
    hourly = {}
    for h, a in near:
        hourly[str(h)] = max(hourly.get(str(h), 0), round(a))
    # climbs on a 20 s grid
    grid, i = [], 0
    t = fx[0][0]
    while t <= fx[-1][0]:
        while i + 1 < len(fx) and fx[i + 1][0] <= t:
            i += 1
        grid.append(fx[i][3]); t += timedelta(seconds=20)
    runs, cur = [], []
    for a, b in zip(grid, grid[1:]):
        v = (b - a) / 20
        if v > 0.3:
            cur.append(v)
        else:
            if len(cur) >= 2:
                runs.append(sum(cur) / len(cur))
            cur = []
    runs.sort()
    return {"date": loc.date().isoformat(), "site": sid, "launch": lname, "launch_ft": lft, "kind": kind,
            "takeoff_local": loc.strftime("%H:%M"), "hours": round((fx[-1][0] - fx[0][0]).total_seconds() / 3600, 2),
            "near_max_ft": round(max(a for _, a in near)) if near else None,
            "max_dist_km": round(max(km(la0, lo0, la, lo) for _, la, lo, _ in fx), 1),
            "hourly": hourly, "n_thermals": len(runs),
            "climb_med": round(runs[len(runs) // 2], 2) if runs else None, "climb_best": round(runs[-1], 2) if runs else None,
            "file": os.path.basename(path)}


def main(out, *srcs):
    L = launches(); files = []
    for s in srcs:
        p = Path(s)
        files += [q for q in p.rglob("*") if q.suffix.lower() == ".igc"] if p.is_dir() else [p]
    rows = []
    for f in sorted(files):
        try:
            r = measure(str(f), L)
        except Exception as e:  # noqa: BLE001
            print("skip", f.name, repr(e)); continue
        if r and r["near_max_ft"] is not None:
            rows.append(r)
    keep = []
    for r in sorted(rows, key=lambda r: (r["date"], r["site"], -r["hours"])):
        if any(k["date"] == r["date"] and k["site"] == r["site"] and abs(k["near_max_ft"] - r["near_max_ft"]) <= 100
               and abs(k["max_dist_km"] - r["max_dist_km"]) <= 1 for k in keep):
            continue
        keep.append(r)
    json.dump(keep, open(out, "w"), indent=0)
    print(f"{len(files)} files, {len(rows)} flights at known sites, {len(keep)} after removing duplicates")


if __name__ == "__main__":
    main(*sys.argv[1:])
