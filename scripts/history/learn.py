"""Build data/learn.json for the admin flights-vs-radar page: every flown site-day joined with the radar's score for
that day (the HRRR replay in history/scores, i.e. what the current radar would have said).

    python scripts/history/learn.py data/flights_measured.json <scores folder with YYYY.jsonl> data/learn.json "<version text>"

One row per site-day: the best flight near the site (highest point within 10 km), the longest flight, the longest
time in the air, and the radar's rating, label, top, base, w*, window, tags and deductions. "Climbed out" means
someone got 500 ft or more over launch. "Site fly" (for the rating table): 30 min or more in the air, or 500 ft over
launch; midday = takeoff before 3:30 pm, the rest are evening flights."""
import json, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLIMB_OUT = 500


def main(flights, scores_dir, out, version):
    F = json.load(open(flights))
    names = {s["id"]: s["name"] for s in json.loads((ROOT / "sites.json").read_text())["sites"]}
    S = {}
    for f in sorted(Path(scores_dir).glob("*.jsonl")):
        for l in open(f):
            x = json.loads(l); S[x["date"]] = x
    by = {}
    for f in F:
        by.setdefault((f["date"], f["site"]), []).append(f)
    days = []
    for (d, site), fl in sorted(by.items()):
        sc = S.get(d); s = (sc or {}).get("sites", {}).get(site)
        if not s or s.get("rating") is None:
            continue
        b = max(fl, key=lambda f: f["near_max_ft"])
        # flights that took off before 3:30 pm judge the day's rating (the radar's window); later ones are evening
        # (glass-off) attempts, counted apart
        mid = [f for f in fl if int(f["takeoff_local"][:2]) + int(f["takeoff_local"][3:]) / 60 < 15.5]
        site_fly = lambda a: bool(a) and (max(f["hours"] for f in a) >= 0.5 or max(f["near_max_ft"] for f in a) - b["launch_ft"] >= CLIMB_OUT)
        lft = b["launch_ft"]
        cm = [f["climb_med"] for f in fl if f.get("climb_med") is not None]
        cb = [f["climb_best"] for f in fl if f.get("climb_best") is not None]
        days.append({"date": d, "site": site, "name": names.get(site, site), "kind": b["kind"], "launch": b["launch"], "launch_ft": lft,
                     "regime": sc.get("regime"), "rating": s["rating"], "label": s.get("label"), "top_ft": s.get("top_ft"),
                     "base_ft": s.get("base_ft"), "wstar": s.get("wstar"), "win": s.get("win"), "tags": s.get("tags", []),
                     "adj": s.get("adj", []), "n_flights": len(fl), "near_max_ft": b["near_max_ft"],
                     "climbed_out": b["near_max_ft"] - lft >= CLIMB_OUT, "best_dist_km": max(f["max_dist_km"] for f in fl),
                     "best_hours": max(f["hours"] for f in fl), "climb_med": max(cm) if cm else None,
                     "climb_best": max(cb) if cb else None, "hourly": b["hourly"],
                     "takeoffs": sorted(f["takeoff_local"] for f in fl), "midday": bool(mid),
                     "mid_site_fly": site_fly(mid) if mid else None,
                     "mid_dist_km": max(f["max_dist_km"] for f in mid) if mid else None,
                     "mid_gain_ft": max(f["near_max_ft"] for f in mid) - lft if mid else None,
                     "eve_site_fly": site_fly([f for f in fl if f not in mid]) if len(mid) < len(fl) else None})
    years = sorted({int(x["date"][:4]) for x in days})
    json.dump({"made": date.today().isoformat(), "version": version, "years": years, "climb_out_ft": CLIMB_OUT, "days": days},
              open(out, "w"), separators=(",", ":"))
    print(f"{len(days)} site-days with a score, years {years}; {len(by) - len(days)} flown site-days without a score")


if __name__ == "__main__":
    main(*sys.argv[1:])
