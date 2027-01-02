"""Every past day's weather at each site, for the "days like this" button: one small file per site.

Replays the HRRR archive with today's scoring (as replay.py does) and keeps, per site and day, the numbers the button
compares: top of lift, thermal strength, wind at launch and at the top of lift, gusts, rain, the score, and what the
flights we have did that day.

    python3 scripts/history/days_like.py score <part> <parts> <work folder>     # slow: one process per part
    python3 scripts/history/days_like.py build <work folder>                    # writes data/days/<site>.json
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITES = ("torrey", "lb", "blossom", "elsinore", "soboba", "otay", "whalesv", "lagunahorse", "marshall")
COLS = ["date", "rating", "top_ft", "wstar", "dir", "mph", "gust", "aloft_dir", "aloft_mph", "wet", "gain_ft", "hours", "km", "flights"]


def score(part, parts, work):
    sys.path.insert(0, str(Path(__file__).parent))
    import replay
    src = Path(replay.__file__).read_text()
    a = '"win", "launch_name")'
    assert src.count(a) == 1
    ns = {"__name__": "replay_diag", "__file__": replay.__file__}
    exec(compile(src.replace(a, '"win", "launch_name", "diag")'), replay.__file__, "exec"), ns)
    d, n = date(2021, 1, 1) + timedelta(days=part), 0
    with open(Path(work) / f"part{part}.jsonl", "w") as f:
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


def build(work):
    days = {}
    for p in Path(work).glob("part*.jsonl"):
        for ln in p.read_text().splitlines():
            j = json.loads(ln)
            days[j["date"]] = j["sites"]
    fl = {}
    for f in json.loads((ROOT / "data/flights_measured.json").read_text()):
        fl.setdefault((f["date"], f["site"]), []).append(f)
    out = ROOT / "data/days"
    out.mkdir(exist_ok=True)
    for s in SITES:
        rows = []
        for d in sorted(days):
            c = days[d].get(s) or {}
            g = (c.get("diag") or {}).get("HRRR")
            if not g or c.get("rating") is None:
                continue
            w, al, v = g.get("wind") or [None] * 3, g.get("aloft") or [None] * 2, fl.get((d, s)) or []
            rows.append([d, round(c["rating"], 1), g.get("top"), g.get("w"), *w, *al, g.get("wet")]
                        + ([round(max(x["near_max_ft"] - x["launch_ft"] for x in v)), max(x["hours"] for x in v), max(x["max_dist_km"] for x in v), len(v)] if v else []))
        (out / f"{s}.json").write_text(json.dumps({"cols": COLS, "days": rows}, separators=(",", ":")))
        print(s, len(rows), "days,", sum(len(r) > 10 for r in rows), "flown,", (out / f"{s}.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    score(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]) if sys.argv[1] == "score" else build(sys.argv[2])
