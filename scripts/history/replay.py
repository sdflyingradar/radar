"""Score past days from the HRRR backfill (history/hrrr/) with today's radar rules, HRRR only.

Each day is scored the way the midday run would have seen it: the clock at 2:10 pm Pacific, the three days before
(for the day type) and the day itself. No global models, no ensembles, no NWS discussion.

  python3 scripts/history/replay.py 2024-11-01 2024-11-30     # writes history/scores/YYYY.jsonl (one line per day)
"""
import gzip
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import build_forecast as bf  # noqa: E402

IN = ROOT / "history" / "hrrr"
OUT = ROOT / "history" / "scores"
TZ = ZoneInfo("America/Los_Angeles")


def load(d):
    f = IN / f"{d.year}" / f"{d.isoformat()}.json.gz"
    return json.load(gzip.open(f)) if f.exists() else None


def stitch(days):
    """Consecutive day files -> one Open-Meteo-shaped response per point (hours joined in order)."""
    base = days[-1]
    out = []
    for k, p in enumerate(base["data"]):
        H = {}
        for rec in days:
            if rec["points"] != base["points"]:
                continue
            for key, vals in rec["data"][k]["hourly"].items():
                H.setdefault(key, []).extend(vals)
        out.append(dict(p, hourly=H, utc_offset_seconds=0))
    grad = {}
    for rec in days:
        grad.update(rec.get("grad") or {})
    return base["points"], out, grad


def score_day(d):
    recs = [r for r in (load(d - timedelta(days=k)) for k in (3, 2, 1, 0)) if r]
    if not recs or recs[-1]["day"] != d.isoformat():
        return None
    ids, data, grad = stitch(recs)
    at = datetime(d.year, d.month, d.day, 14, 10, tzinfo=TZ)
    bf._NOW = at
    bf.GRAD.clear()
    if grad:
        last = max(grad)
        bf.GRAD.update({"obs": {"now": grad[last], "at": last + ":00Z", "n": 0}, "obs_hourly": {},
                        "models": {"HRRR": {"bias": 0.0, "n": 0, "daily": bf.daily_gradient(grad), "hourly": grad}}})
    parents = json.loads((ROOT / "sites.json").read_text())["sites"]
    now_sites = {s["id"]: s for s in bf.expand_sites(parents)}
    keep = [k for k, sid in enumerate(ids) if sid in now_sites]
    sites = [now_sites[ids[k]] for k in keep]
    det = {"HRRR": ("ncep_hrrr_conus", [data[k] for k in keep],
                    {"name": "HRRR", "status": "ok", "run": at.isoformat(), "fetched": at.isoformat(), "note": "NOAA archive"})}
    log = []
    result = bf.build(sites, det, {}, None, log, sources=[], parents=parents, cdata=None)
    day = next((x for x in result.get("days", []) if x.get("date") == d.isoformat()), None)
    if not day:
        return None
    keepk = ("rating", "label", "top_ft", "base_ft", "wstar", "tags", "adj", "rain_p", "p_fly", "p_xc", "win", "launch_name")
    return {"date": d.isoformat(), "regime": (day.get("regime") or {}).get("type"),
            "sites": {k: {kk: v.get(kk) for kk in keepk} for k, v in day["sites"].items()}}


def main(a, b):
    """Days not scored yet (all days with ALL=1, after a rule change)."""
    import os
    d, end = date.fromisoformat(a), date.fromisoformat(b)
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    if os.environ.get("ALL") != "1":
        for f in OUT.glob("*.jsonl"):
            done |= {json.loads(ln)["date"] for ln in f.read_text().splitlines() if ln.strip()}
    while d <= end:
        if d.isoformat() in done:
            d += timedelta(days=1)
            continue
        try:
            r = score_day(d)
        except Exception as e:  # noqa: BLE001
            r = None
            print(f"{d}: {e!r}", flush=True)
        if r:
            f = OUT / f"{d.year}.jsonl"
            old = [ln for ln in (f.read_text().splitlines() if f.exists() else []) if not ln.startswith(f'{{"date": "{d.isoformat()}"')]
            f.write_text("\n".join(sorted(old + [json.dumps(r)])) + "\n")
            print(d, r["regime"], {k: round(v["rating"], 1) for k, v in r["sites"].items() if v.get("rating") is not None}, flush=True)
        d += timedelta(days=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
