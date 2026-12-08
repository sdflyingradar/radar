"""Lapse study: each lapse station against the aircraft air at its own height (SAN ascents/descents within 45 min),
by time of day. Run on a checkout of the 'lapse-data' branch: lapse_study.py <lapse-data dir>.
Prints per station: mean (station - aircraft) in C, its spread, and the count, for day (10-4), night (8 pm-6 am)
and the hours between. A small, steady difference = the station shows the free air at its height."""
import csv, glob, json, os, sys
from collections import defaultdict
from datetime import datetime, timedelta

D = sys.argv[1] if len(sys.argv) > 1 else "rec"
ST = json.load(open(os.path.join(os.path.dirname(__file__), "..", "live", "stations.json")))
iso = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
obs = [(r["id"], iso(r["time"]), float(r["t_c"])) for f in sorted(glob.glob(f"{D}/obs/*.csv"))
       for r in csv.DictReader(open(f)) if r["t_c"] and r["id"] in ST]
prof = [(iso(p["t"]), p) for f in sorted(glob.glob(f"{D}/profiles/*.json")) for p in json.load(open(f)) if p["ap"] == "SAN"]


def at(lev, z):
    for (a, t, *_), (b, u, *_) in zip(lev, lev[1:]):
        if a <= z <= b and b > a:
            return t + (u - t) * (z - a) / (b - a)
    return None


res = defaultdict(lambda: defaultdict(list))
for sid, t, tc in obs:
    near = sorted(((abs((pt - t).total_seconds()), p) for pt, p in prof if abs((pt - t).total_seconds()) <= 2700), key=lambda x: x[0])[:3]
    v = [x for x in (at(p["lev"], ST[sid]["ft"] * 0.3048) for _, p in near) if x is not None]
    if v:
        lh = (t - timedelta(hours=8)).hour
        res[sid]["day" if 10 <= lh <= 16 else "night" if lh >= 20 or lh <= 6 else "between"].append(tc - sum(v) / len(v))


def st(x):
    if len(x) < 3:
        return "-"
    m = sum(x) / len(x)
    return f"{m:+.1f} ±{(sum((v - m) ** 2 for v in x) / (len(x) - 1)) ** .5:.1f} (n={len(x)})"


for sid in sorted(res, key=lambda s: ST[s]["ft"]):
    print(f'{ST[sid]["ft"]:>5} ft  {sid:6} {ST[sid]["name"][:24]:24}  day {st(res[sid]["day"]):18} night {st(res[sid]["night"]):18} between {st(res[sid]["between"])}')
