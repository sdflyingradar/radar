"""The lapse page's one number, hour by hour, from everything the recorder has saved: the same stations and the same
method as the page (data/lapse_corr.json: only the checked stations, each with its time-of-day offset removed; a
straight line through them between 700 and 5,600 ft; at least 12 stations). Writes <rec>/lapse_history.json, which
the page reads from the 'lapse-data' branch for its scroll-back chart.

    python scripts/live/lapse_history.py <rec folder with obs/>"""
import csv, glob, json, os, sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REC = sys.argv[1] if len(sys.argv) > 1 else "rec"
ST = json.load(open(os.path.join(HERE, "stations.json")))
CORR = json.load(open(os.path.join(HERE, "..", "..", "data", "lapse_corr.json")))["stations"]
LO, HI, MIN_N = 700, 5600, 12


def local(t):
    """Local time in San Diego (PDT from the 2nd Sunday of March to the 1st Sunday of November)."""
    y = t.year
    m = datetime(y, 3, 8, 10, tzinfo=timezone.utc); m += timedelta(days=(6 - m.weekday()) % 7)
    n = datetime(y, 11, 1, 9, tzinfo=timezone.utc); n += timedelta(days=(6 - n.weekday()) % 7)
    return t + timedelta(hours=-7 if m <= t < n else -8)


def offset(sid, t):
    """The station's offset for this local hour, from its own calendar month when the check has one."""
    e = CORR.get(sid) or {}
    off = e.get("off") or {}
    o = (e.get("offm") or {}).get(str(local(t).month)) or off
    k = str(min(17, max(9, local(t).hour)))
    return o.get(k, off.get(k, 0.0))


def lapse(points):
    p = [(h, t) for h, t in points if LO <= h <= HI]
    if len(p) < MIN_N:
        return None
    n = len(p); mh = sum(h for h, _ in p) / n; mt = sum(t for _, t in p) / n
    b = sum((h - mh) ** 2 for h, _ in p)
    return round(-sum((h - mh) * (t - mt) for h, t in p) / b * 1000, 2) if b else None


# the newest reading of each checked station in each UTC hour
by_hour = {}
for fn in sorted(glob.glob(os.path.join(REC, "obs", "*.csv"))):
    for r in csv.DictReader(open(fn)):
        sid = r["id"]
        if not r["t_c"] or not (CORR.get(sid) or {}).get("keep") or sid not in ST:
            continue
        t = datetime.fromisoformat(r["time"].replace("Z", "+00:00"))
        key = t.strftime("%Y-%m-%dT%H")
        slot = by_hour.setdefault(key, {})
        if sid not in slot or slot[sid][0] < t:
            slot[sid] = (t, float(r["t_c"]))

hourly = {}
for key in sorted(by_hour):
    pts = [(ST[sid]["ft"], tc - offset(sid, t)) for sid, (t, tc) in by_hour[key].items()]
    v = lapse(pts)
    if v is not None:
        hourly[key] = v

json.dump({"made": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "unit": "°C per 1,000 ft", "layer_ft": [LO, HI],
           "hourly": hourly}, open(os.path.join(REC, "lapse_history.json"), "w"), separators=(",", ":"))
print(f"lapse history: {len(hourly)} hours, {min(hourly) if hourly else '-'} to {max(hourly) if hourly else '-'}")
