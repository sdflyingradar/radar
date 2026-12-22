"""Check every lapse station against the free air and write data/lapse_corr.json: which stations to use, and each
kept station's warmth offset per local hour (9 am - 5 pm), per calendar month, so the sun's changing strength
through the year gets its own correction.

Reference air: aircraft climbs and descents at San Diego airport (above any inversion below 1,800 m) (profiles/*.json from profiles.py) within 45 min
of a reading, interpolated to the station's height; and the 4 pm (00Z) Miramar balloon (Iowa Mesonet RAOB
archive, cached in <rec>/balloons/) within 40 min.

Offsets: a station's mean (station - air) per month and local hour; with fewer than 4 days in that month-hour,
its offset over all months for that hour. Quality (over the last DAYS days, a year): kept if at least 10 days, day-to-day
scatter of the corrected reading against the other stations that hour <= 1.2 C in a typical month, warm vs cold days within 0.8 C, r >= 0.85 with the aircraft, balloon
spread <= 1.6 C, midday offset under 4 C (the cuts of the first check, Dec 2026).

    python scripts/live/station_check.py <rec folder with obs/ and profiles/> [out json]"""
import csv, glob, json, os, sys, time, urllib.request
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from statistics import mean, median, pstdev

HERE = os.path.dirname(os.path.abspath(__file__))
REC = sys.argv[1] if len(sys.argv) > 1 else "rec"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "..", "data", "lapse_corr.json")
ST = json.load(open(os.path.join(HERE, "stations.json")))
DAYS = int(os.environ.get("CHECK_DAYS", 365))   # quality window
HOURS = range(9, 18)
CUT = dict(days=10, day_sd=1.2, warmcold=0.8, corr=0.85, bal_sd=1.6, noon=4.0)
FT = 0.3048


def pac(t):
    """Local San Diego time (PDT 2nd Sun Mar - 1st Sun Nov)."""
    y = t.year
    m = datetime(y, 3, 8, 10, tzinfo=timezone.utc); m += timedelta(days=(6 - m.weekday()) % 7)
    n = datetime(y, 11, 1, 9, tzinfo=timezone.utc); n += timedelta(days=(6 - n.weekday()) % 7)
    return t + timedelta(hours=-7 if m <= t < n else -8)


def interp(lev, z):
    for a, b in zip(lev, lev[1:]):
        if a[0] <= z <= b[0] and b[0] > a[0]:
            return a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0])
    return None


def corr(x, y):
    mx, my = mean(x), mean(y)
    sx = sum((a - mx) ** 2 for a in x) ** .5; sy = sum((b - my) ** 2 for b in y) ** .5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else 0.0


# ---- reference profiles (SAN), sorted by time
prof = []
for fn in sorted(glob.glob(os.path.join(REC, "profiles", "*.json"))):
    for p in json.load(open(fn)):
        lev = sorted(([l[0], l[1]] for l in (p.get("lev") or []) if l[0] is not None and l[1] is not None), key=lambda l: l[0])   # some climbs lack a value
        if p.get("ap") == "SAN" and len(lev) >= 2:
            prof.append((datetime.strptime(p["t"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc), lev))



def inv_top(lev, top=1800, by=1.0):
    """Top of a marine-layer or subsidence inversion below `top` m (the air warms by more than `by` C going up):
    the height of the warmest air under `top` m, else 0. Below that height the coastal air is not what inland
    stations sit in (cool marine air under, or a sun-baked mixed layer inland), so a climb counts as the reference
    only above it. On most summer days this leaves only the stations above the marine layer."""
    lo = None; inv = False
    for z, t in lev:
        if z > top:
            break
        lo = t if lo is None else min(lo, t)
        inv = inv or t - lo > by
    if not inv:
        return 0
    below = [(t, z) for z, t in lev if z <= top]
    return max(below)[1] if below else 0


prof.sort(key=lambda x: x[0])
# a few aircraft report nonsense (a steady ~2 C on a 30 C day): drop a climb that is more than 4 C off the median of
# the other San Diego climbs within 3 hours, at 300 m and at 1,200 m
for zq in (300, 1200):
    v = [(p[0], interp(p[1], zq)) for p in prof]
    ts = [t for t, _ in v]
    good = []
    for i, (t, x) in enumerate(v):
        lo_, hi_ = bisect_left(ts, t - timedelta(hours=3)), bisect_left(ts, t + timedelta(hours=3, seconds=1))
        near = [v[j][1] for j in range(lo_, hi_) if j != i and v[j][1] is not None]
        if x is None or len(near) < 3 or abs(x - median(near)) <= 4:
            good.append(prof[i])
    prof = good
prof = [(p[0], p[1], inv_top(p[1])) for p in prof]
PT = [p[0] for p in prof]
if not prof:
    sys.exit("no SAN aircraft profiles")
t_end = PT[-1]; t_start = t_end - timedelta(days=DAYS)


def air_at(t, z):
    """Free-air temperature at height z (m): the median of the SAN climbs within 45 min that reach it, above any inversion."""
    i = bisect_left(PT, t); vals = []
    for j in range(max(0, i - 40), min(len(prof), i + 40)):
        if abs((PT[j] - t).total_seconds()) <= 2700 and z > prof[j][2] + 50:
            v = interp(prof[j][1], z)
            if v is not None:
                vals.append(v)
    return median(vals) if vals else None


# ---- balloons (4 pm, 00Z), cached
bdir = os.path.join(REC, "balloons"); os.makedirs(bdir, exist_ok=True)
bal = {}
# only the days that have station readings, and at most 15 minutes of trying (the archive can be slow; the rest next week)
obs_days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(REC, "obs", "*.csv")))
d = datetime.strptime(obs_days[0], "%Y-%m-%d").date(); fetch_by = time.time() + 900
while d <= t_end.date() + timedelta(days=1):
    key = d.strftime("%Y%m%d"); fn = os.path.join(bdir, f"NKX_{key}_00Z.json")
    if not os.path.exists(fn) and d <= datetime.now(timezone.utc).date() and time.time() < fetch_by:
        try:
            u = f"https://mesonet.agron.iastate.edu/json/raob.py?ts={key}0000&station=KNKX"
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "sdflyingradar"}), timeout=20) as r:
                j = json.loads(r.read())
            lev = sorted([[x["hght"], x["tmpc"]] for x in (j.get("profiles") or [{}])[0].get("profile", []) if x.get("hght") is not None and x.get("tmpc") is not None])
            json.dump(lev, open(fn, "w"))
        except Exception:  # noqa: BLE001
            pass
    if os.path.exists(fn):
        lev = json.load(open(fn))
        if lev:
            bal[datetime(d.year, d.month, d.day, tzinfo=timezone.utc)] = lev
    d += timedelta(days=1)

# ---- readings matched to the free air
rows = defaultdict(list)        # sid -> [(t_utc, local, tc, air)]
brow = defaultdict(list)        # sid -> [(local, tc, balloon)]
for fn in sorted(glob.glob(os.path.join(REC, "obs", "*.csv"))):
    for r in csv.DictReader(open(fn)):
        sid = r["id"]
        if sid not in ST or not r["t_c"]:
            continue
        t = datetime.strptime(r["time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        lt = pac(t); z = ST[sid]["ft"] * FT
        if lt.hour in HOURS:
            a = air_at(t, z)
            if a is not None:
                rows[sid].append((t, lt, float(r["t_c"]), a))
        b0 = t.replace(minute=0, second=0) + (timedelta(hours=1) if t.minute >= 30 else timedelta())
        if b0.hour == 0 and abs((t - b0).total_seconds()) <= 2400 and b0 in bal:
            bv = interp(bal[b0], z) if z > inv_top(bal[b0]) + 50 else None
            if bv is not None:
                brow[sid].append((lt, float(r["t_c"]), bv))

# ---- offsets and quality (regions carried over from the previous check, for the map)
try:
    OLD = json.load(open(OUT))["stations"]
except Exception:  # noqa: BLE001
    OLD = {}
out = {}
# pass 1: each station's offsets
S1 = {}
for sid in ST:
    R = rows.get(sid, [])
    # one reading per station per local hour (the recorder's hourly snapshot; backfill thinned the same way)
    seen = {}
    for x in R:
        seen.setdefault((x[1].strftime("%Y-%m-%d %H")), x)
    R = list(seen.values())
    byh, bymh = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for t, lt, tc, a in R:
        byh[lt.hour].append(tc - a); bymh[lt.month][lt.hour].append((lt.date(), tc - a))
    off = {str(h): round(mean(v), 2) for h, v in sorted(byh.items()) if len(v) >= 4}
    offm = {}
    for m, hh in sorted(bymh.items()):
        if len({d for v in hh.values() for d, _ in v}) < 10:      # a month needs 10 days of its own
            continue
        o = {}
        for h, v in sorted(hh.items()):
            if len({d for d, _ in v}) >= 4:
                o[str(h)] = round(mean(x for _, x in v), 2)
            elif str(h) in off:
                o[str(h)] = off[str(h)]
        if o:
            offm[str(m)] = o
    S1[sid] = (R, off, offm)


def o_at(sid, lt):
    _, off, offm = S1[sid]
    o = offm.get(str(lt.month)) or off
    return o.get(str(min(17, max(9, lt.hour))), off.get(str(lt.hour), 0.0))


# pass 2: what all stations did together each hour. Offshore days, marine layers and inversions push every inland
# station away from the coastal aircraft at once; that is weather, not a faulty station, so a station is judged by
# how far it strays from the others in the same hour.
peer = defaultdict(list)
for sid, (R, off, offm) in S1.items():
    if len({x[1].date() for x in R}) >= CUT["days"]:
        for t, lt, tc, a in R:
            peer[lt.strftime("%Y-%m-%d %H")].append(tc - a - o_at(sid, lt))
peer = {k: median(v) for k, v in peer.items() if len(v) >= 10}

# pass 3: quality
for sid, (R, off, offm) in S1.items():
    Q = [x for x in R if x[0] >= t_start and x[1].strftime("%Y-%m-%d %H") in peer]
    rec = {"region": (OLD.get(sid) or {}).get("region")}
    why = None
    days = sorted({x[1].date() for x in Q})
    if len(days) < CUT["days"]:
        why = f"only {len(days)} days with aircraft matches"
    else:
        res = defaultdict(list); airday = defaultdict(list)
        for t, lt, tc, a in Q:
            res[lt.date()].append(tc - a - o_at(sid, lt) - peer[lt.strftime("%Y-%m-%d %H")]); airday[lt.date()].append(a)
        dm = {d: mean(v) for d, v in res.items()}
        # day-to-day stray in a typical month: the median over months with 8+ days (seasons differ in how much
        # the weather moves stations apart; a faulty station strays in every month)
        bym = defaultdict(list)
        for d, v in dm.items():
            bym[(d.year, d.month)].append(v)
        msd = [pstdev(v) for v in bym.values() if len(v) >= 8]
        day_sd = median(msd) if msd else pstdev(list(dm.values()))
        # warm vs cold days within each month (so summer vs winter is the monthly offsets' job, not a fault)
        mmid = defaultdict(list)
        for d, v in airday.items():
            mmid[(d.year, d.month)].append(mean(v))
        mmid = {k: median(v) for k, v in mmid.items()}
        warm = [dm[d] for d in dm if mean(airday[d]) >= mmid[(d.year, d.month)]]
        cold = [dm[d] for d in dm if mean(airday[d]) < mmid[(d.year, d.month)]]
        wc = mean(warm) - mean(cold) if warm and cold else 0.0
        r_ = corr([x[2] - o_at(sid, x[1]) for x in Q], [x[3] for x in Q])     # corrected reading vs the free air
        Bm = defaultdict(list)
        for lt, tc, bv in brow.get(sid, []):
            if lt.replace(tzinfo=timezone.utc) >= t_start - timedelta(hours=8):
                Bm[(lt.year, lt.month)].append(tc - bv - o_at(sid, lt))
        B = [x - mean(v) for v in Bm.values() if len(v) >= 3 for x in v]      # spread around each month's own mean
        bsd = pstdev(B) if len(B) >= 4 else None
        noon = min([max(abs(o.get("12", 0)), abs(o.get("13", 0))) for o in offm.values()] or [max(abs(off.get("12", 0)), abs(off.get("13", 0)))])
        rec.update(days=len(days), day_sd=round(day_sd, 2), warmcold=round(wc, 2), corr=round(r_, 3),
                   bal_n=len(B), bal_sd=None if bsd is None else round(bsd, 2), noon=round(noon, 2))
        if day_sd > CUT["day_sd"]: why = f"strays from the other stations day to day ({day_sd:.1f} °C)"
        elif abs(wc) > CUT["warmcold"]: why = f"warm vs cold days differ by {wc:+.1f} °C"
        elif r_ < CUT["corr"]: why = f"follows the free air poorly (r {r_:.2f})"
        elif bsd is not None and bsd > CUT["bal_sd"]: why = f"balloon spread {bsd:.1f} °C"
        elif noon >= CUT["noon"]: why = f"midday offset {noon:.1f} °C even in its calmest month"
    rec["keep"] = why is None
    if why: rec["why"] = why
    else: rec["off"] = off; rec["offm"] = offm
    out[sid] = rec

kept = sum(v["keep"] for v in out.values())
doc = {"made": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
       "period": f"{max(t_start, min(x[0] for v in S1.values() for x in v[0])):%Y-%m-%d} – {t_end:%Y-%m-%d}", "hours": "local 9-17",
       "rule": "station minus free air (SAN aircraft within 45 min at station height), mean per calendar month and local hour; "
               "fewer than 4 days in a month-hour -> that hour's mean over all months. Kept: >=10 days, day scatter <=1.2 C, "
               "warm-cold <=0.8 C, r>=0.85, balloon spread <=1.6 C, midday offset <4 C in its calmest month. Scatter and warm-cold are measured against the median of all stations in the same hour; aircraft climbs with an inversion below 1,800 m and faulty aircraft are left out of the reference.",
       "kept": kept, "stations": out}
json.dump(doc, open(OUT, "w"), indent=0, ensure_ascii=False)
print(f"station check {doc['period']}: kept {kept} of {len(out)}; months {sorted({m for v in out.values() for m in v.get('offm', {})}, key=int)}")
