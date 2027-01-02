"""The flown days behind the "Days like this" button: one file per site with each flown day's weather, and the tracks.

Only the radar admin's own flights (by the pilot name in the IGC header) get a track: the repo is public, and other
pilots' files were shared for tuning, not for publishing. No names are written.

    python3 scripts/history/days_like.py score <part> <parts> <work folder> [from-date]   # replay, one process per part
    python3 scripts/history/days_like.py build <work folder> <igc folder> [...]           # data/days/<site>.json + tracks/
"""
import gzip
import json
import math
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
SITES = ("torrey", "lb", "blossom", "elsinore", "soboba", "otay", "whalesv", "lagunahorse", "marshall")
OWN = re.compile(r"^(jerome|jerry) mertens$", re.I)
ABOVE = (1000, 2000, 3000, 4500)            # the wind profile: these heights over launch, 11 am-2 pm


def score(part, parts, work, start="2021-01-01"):
    import replay
    src = Path(replay.__file__).read_text()
    a = '"win", "launch_name")'
    assert src.count(a) == 1
    ns = {"__name__": "replay_diag", "__file__": replay.__file__}
    exec(compile(src.replace(a, '"win", "launch_name", "diag")'), replay.__file__, "exec"), ns)
    d, n = date.fromisoformat(start) + timedelta(days=part), 0
    with open(Path(work) / f"part{part}{'' if start == '2021-01-01' else '_' + start}.jsonl", "w") as f:
        while d <= date.today():
            try:
                r = ns["score_day"](d)
            except Exception as e:  # noqa: BLE001
                r = None
                print(d, repr(e)[:120], flush=True)
            if r:
                keep = {k: {x: v.get(x) for x in ("rating", "label", "top_ft", "wstar", "diag")} for k, v in r["sites"].items() if k in SITES}
                f.write(json.dumps({"date": r["date"], "sites": keep}) + "\n")
                n += 1
            d += timedelta(days=parts)
    print("part", part, n, "days")


def profile(d, site, launch_ft):
    """Mean wind [direction, mph] at ABOVE heights over launch, 11 am-2 pm, from the archive's pressure levels."""
    f = ROOT / "history/hrrr" / d[:4] / f"{d}.json.gz"
    if not f.exists():
        return None
    j = json.load(gzip.open(f))
    k = next((i for i, p in enumerate(j["points"]) if p == site or p.startswith(site + "@")), None)
    if k is None:
        return None
    H, out = j["data"][k]["hourly"], []
    lv = [x for x in (1000, 975, 950, 925, 900, 875, 850, 800, 700, 600, 500) if f"geopotential_height_{x}hPa" in H]
    hrs = [i for i, t in enumerate(H["time"]) if 11 <= int(t[11:13]) <= 14]
    for up in ABOVE:
        z, us, vs = (launch_ft + up) / 3.28084, [], []
        for i in hrs:
            P = []
            for x in lv:
                g, s, w = (H[f"{n}_{x}hPa"][i] for n in ("geopotential_height", "wind_speed", "wind_direction"))
                if None not in (g, s, w):
                    P.append((g, -s * math.sin(math.radians(w)), -s * math.cos(math.radians(w))))
            P.sort()
            for a, b in zip(P, P[1:]):
                if a[0] <= z <= b[0]:
                    q = (z - a[0]) / ((b[0] - a[0]) or 1)
                    us.append(a[1] + q * (b[1] - a[1])); vs.append(a[2] + q * (b[2] - a[2]))
                    break
        if not us:
            return None
        u, v = sum(us) / len(us), sum(vs) / len(vs)
        out.append([round(math.degrees(math.atan2(-u, -v)) % 360), round(math.hypot(u, v), 1)])
    return out


def track(path):
    """The flight as small whole numbers: seconds, latitude and longitude (1e-5 deg), height (ft), each as steps."""
    import flights as fl
    fx = fl.parse(path)
    t0, keep = fx[0][0], []
    step = max(5, (fx[-1][0] - t0).total_seconds() / 900)          # at most ~900 points
    for q in fx:
        s = (q[0] - t0).total_seconds()
        if not keep or s - keep[-1][0] >= step or q is fx[-1]:
            keep.append([round(s), round(q[1] * 1e5), round(q[2] * 1e5), round(q[3] * 3.28084)])
    loc = fl.pac(t0)
    d = [keep[0]] + [[b - a for a, b in zip(p, q)] for p, q in zip(keep, keep[1:])]
    return {"t0": loc.hour * 3600 + loc.minute * 60 + loc.second, "d": [v for r in d for v in r]}


def build(work, *igc):
    import flights as fl
    days = {}
    for p in Path(work).glob("part*.jsonl"):
        for ln in p.read_text().splitlines():
            j = json.loads(ln)
            days[j["date"]] = j["sites"]
    L, rows = fl.launches(), []
    for folder in igc:
        for p in sorted(q for q in Path(folder).rglob("*") if q.suffix.lower() == ".igc"):
            m = re.search(r"^H[FOP]PLT[^:\n]*:?(.*)$", open(p, errors="ignore").read(4000), re.M)
            if not m or not OWN.match(m.group(1).strip()):
                continue
            try:
                r = fl.measure(str(p), L)
            except Exception as e:  # noqa: BLE001
                print("skip", p.name, repr(e)[:80]); continue
            if r and r["near_max_ft"] is not None and not any(
                    k["date"] == r["date"] and k["site"] == r["site"] and abs(k["near_max_ft"] - r["near_max_ft"]) <= 150
                    and abs(k["max_dist_km"] - r["max_dist_km"]) <= 1 for k, _ in rows):
                rows.append((r, p))
    out = ROOT / "data/days"
    (out / "tracks").mkdir(parents=True, exist_ok=True)
    total = 0
    for s in SITES:
        D = {}
        for r, p in sorted((x for x in rows if x[0]["site"] == s), key=lambda x: (x[0]["date"], x[0]["takeoff_local"])):
            c = (days.get(r["date"]) or {}).get(s) or {}
            g = (c.get("diag") or {}).get("HRRR")
            pr = profile(r["date"], s, r["launch_ft"] or 0)
            if not g or c.get("rating") is None or not pr:
                print("no weather for", r["date"], s); continue
            w = g.get("wind") or [None] * 3
            e = D.setdefault(r["date"], {"date": r["date"], "rating": round(c["rating"], 1), "top": g.get("top"), "w": g.get("w"),
                                         "wind": w, "prof": pr, "wet": g.get("wet") or 0, "fl": []})
            fid = f"{s}-{r['date']}-{len(e['fl']) + 1}"
            tj = json.dumps(track(str(p)), separators=(",", ":"))
            (out / "tracks" / f"{fid}.json").write_text(tj)
            total += len(tj)
            e["fl"].append({"id": fid, "off": r["takeoff_local"], "h": r["hours"], "max": r["near_max_ft"], "gain": r["near_max_ft"] - (r["launch_ft"] or 0),
                            "km": r["max_dist_km"], "climb": r["climb_best"], "launch_ft": r["launch_ft"]})
        if D:
            (out / f"{s}.json").write_text(json.dumps({"days": [D[k] for k in sorted(D)]}, separators=(",", ":")))
            print(s, len(D), "flown days,", sum(len(e["fl"]) for e in D.values()), "flights")
    (out / "sites.json").write_text(json.dumps([s for s in SITES if (out / f"{s}.json").exists()]))
    print("tracks", total // 1024, "KB")


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:])
    else:
        build(*sys.argv[2:])
