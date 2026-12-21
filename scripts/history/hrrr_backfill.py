"""Backfill past days with HRRR from NOAA's public archive (AWS, Zarr copy), for re-scoring old days and IGC tuning.

The live radar gets HRRR from Open-Meteo. NOAA's own archive has no call limit, so years of past days come from there:
  - the profile (11 pressure levels: temperature, wind, height) and 2 m temperature and dew point from each hour's
    analysis (prs/<day>/<day>_<HH>z_anl.zarr),
  - wind 10 m, gusts, rain, CAPE, sunshine, clouds, boundary layer, heat flux, sea-level pressure from that day's
    06Z forecast run, hours 1-30 (sfc/<day>/<day>_06z_fcst.zarr), which is what a morning forecast would have had.
Values are read at every radar point (sites, launches, height points) and written in the shape Open-Meteo returns,
so the radar's own scoring replays them unchanged (scripts/history/replay.py).

  python3 scripts/history/hrrr_backfill.py 2024-11-01 2024-11-30      # one file per local day
  out: history/hrrr/YYYY/YYYY-MM-DD.json.gz  {"points": [ids], "data": [{hourly: {...}}, ...], "grad": {...}}
"""
import concurrent.futures as cf
import gzip
import json
import math
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numcodecs
import numpy as np
import pyproj

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import build_forecast as bf  # noqa: E402

BUCKET = "https://hrrrzarr.s3.amazonaws.com"
TZ = ZoneInfo("America/Los_Angeles")
OUT = ROOT / "history" / "hrrr"
LEVELS = [1000, 975, 950, 925, 900, 875, 850, 800, 700, 600, 500]
KT = 1.943844
LAX, DAG = (33.938, -118.389), (34.854, -116.787)       # the LAX-DAG pressure gradient (Santa Ana)

_P = pyproj.Proj(proj="lcc", lat_0=38.5, lon_0=-97.5, lat_1=38.5, lat_2=38.5, R=6371229)
_X0, _Y0 = _P(-122.719528, 21.138123)                    # HRRR grid corner (1799 x 1059 at 3 km)
_CODEC = numcodecs.Blosc()
_N = math.sin(math.radians(38.5))


def grid_ij(lat, lon):
    x, y = _P(lon, lat)
    return int(round((y - _Y0) / 3000)), int(round((x - _X0) / 3000))


def rot(lon):
    """HRRR winds are grid-relative; the angle that turns them to north-relative at this longitude (radians)."""
    return math.radians(_N * (lon + 97.5))


def get(url, shape, tries=7):
    for k in range(tries):
        try:
            raw = urllib.request.urlopen(url, timeout=60).read()
            buf = bytes(_CODEC.decode(raw)); n = math.prod(shape)
            # the archive stores float32 from Aug 2024 and float16 before (some fields of Aug 19, 2024 too):
            # tell them apart by the chunk's size
            if len(buf) == 4 * n:
                return np.frombuffer(buf, dtype="<f4").reshape(shape)
            if len(buf) == 2 * n:
                return np.frombuffer(buf, dtype="<f2").astype("<f4").reshape(shape)
            return None                                   # a chunk of another size: treat as missing, don't retry
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if k == tries - 1:
                raise
        except Exception:
            if k == tries - 1:
                raise
        time.sleep(min(30, 1.5 * 2 ** k))


def points():
    parents = json.loads((ROOT / "sites.json").read_text())["sites"]
    pts = bf.expand_sites(parents)
    return pts


def tile(store, day, hh, kind, path, ci, cj, nt=None):
    g, v = path.split("/")
    url = f"{BUCKET}/{store}/{day}/{day}_{hh:02d}z_{kind}.zarr/{g}/{v}/{g}/{v}/" + (f"0.{ci}.{cj}" if nt else f"{ci}.{cj}")
    return get(url, (nt, 150, 150) if nt else (150, 150))


def fetch_day(d, pts, threads=24):
    """One local day (00-23 Pacific) at every point, Open-Meteo shaped."""
    ij = [grid_ij(p["lat"], p["lon"]) for p in pts]
    ij_lax, ij_dag = grid_ij(*LAX), grid_ij(*DAG)
    chunks = sorted({(i // 150, j // 150) for i, j in ij + [ij_lax, ij_dag]})
    t0 = datetime(d.year, d.month, d.day, tzinfo=TZ).astimezone(timezone.utc)
    hours = [t0 + timedelta(hours=k) for k in range(24)]
    jobs = {}
    with cf.ThreadPoolExecutor(threads) as ex:
        for h in hours:
            day, hh = h.strftime("%Y%m%d"), h.hour
            fields = [f"{L}mb/{v}" for L in LEVELS for v in ("TMP", "UGRD", "VGRD", "HGT")] + ["2m_above_ground/TMP", "2m_above_ground/DPT"]
            for f in fields:
                for c in chunks:
                    jobs[("anl", h, f, c)] = ex.submit(tile, "prs", day, hh, "anl", f, *c)
        run = datetime(d.year, d.month, d.day, 6, tzinfo=timezone.utc)   # the day's 06Z run (10-11 pm the evening before)
        rday = run.strftime("%Y%m%d")
        sfc = ["10m_above_ground/UGRD", "10m_above_ground/VGRD", "surface/GUST", "surface/PRATE", "surface/CAPE", "surface/DSWRF",
               "entire_atmosphere/TCDC", "low_cloud_layer/LCDC", "middle_cloud_layer/MCDC", "high_cloud_layer/HCDC",
               "surface/HPBL", "surface/SHTFL", "mean_sea_level/MSLMA", "surface/HGT"]
        for f in sfc:
            for c in chunks:
                jobs[("fc", None, f, c)] = ex.submit(tile, "sfc", rday, 6, "fcst", f, *c, 48)
        res = {k: f.result() for k, f in jobs.items()}

    def at(arr, i, j):
        return None if arr is None else float(arr[i % 150, j % 150])

    def fc(f, i, j, h):
        """the 06Z run's value for hour h (lead = hours after 06Z; index lead-1: the archive starts at hour 1)."""
        a = res[("fc", None, f, (i // 150, j // 150))]
        k = int((h - run).total_seconds() // 3600) - 1
        return None if a is None or not 0 <= k < a.shape[0] else float(a[k, i % 150, j % 150])

    out = []
    for p, (i, j) in zip(pts, ij):
        c, a = (i // 150, j // 150), rot(p["lon"])
        H = {"time": [h.astimezone(TZ).strftime("%Y-%m-%dT%H:00") for h in hours]}
        ground_model = fc("surface/HGT", i, j, hours[0] + timedelta(hours=1))
        target = None if p.get("_hpoint") else (p.get("model_ground_ft", p.get("lz_ft")) or 0) / 3.28084
        def col(k, v):
            H.setdefault(k, []).append(None if v is None else round(v, 1))
        for h in hours:
            t2 = at(res[("anl", h, "2m_above_ground/TMP", c)], i, j)
            dp = at(res[("anl", h, "2m_above_ground/DPT", c)], i, j)
            dz = 0 if target is None or ground_model is None else ground_model - target   # Open-Meteo's elevation downscaling
            col("temperature_2m", None if t2 is None else t2 - 273.15 + 0.0065 * dz)
            col("dew_point_2m", None if dp is None else dp - 273.15)          # Open-Meteo leaves the dew point as is
            pr = fc("surface/PRATE", i, j, h)
            col("precipitation", None if pr is None else pr * 3600)
            col("cape", fc("surface/CAPE", i, j, h))
            col("shortwave_radiation", fc("surface/DSWRF", i, j, h))
            col("cloud_cover", fc("entire_atmosphere/TCDC", i, j, h))
            u, v = fc("10m_above_ground/UGRD", i, j, h), fc("10m_above_ground/VGRD", i, j, h)
            if u is None or v is None:
                col("wind_speed_10m", None); col("wind_direction_10m", None)
            else:
                ue, ve = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
                col("wind_speed_10m", math.hypot(ue, ve) * KT); col("wind_direction_10m", (math.degrees(math.atan2(-ue, -ve)) + 360) % 360)
            g = fc("surface/GUST", i, j, h)
            col("wind_gusts_10m", None if g is None else g * KT)
            col("cloud_cover_low", fc("low_cloud_layer/LCDC", i, j, h))
            col("cloud_cover_mid", fc("middle_cloud_layer/MCDC", i, j, h))
            col("cloud_cover_high", fc("high_cloud_layer/HCDC", i, j, h))
            col("boundary_layer_height", fc("surface/HPBL", i, j, h))
            for L in LEVELS:
                T = at(res[("anl", h, f"{L}mb/TMP", c)], i, j)
                u = at(res[("anl", h, f"{L}mb/UGRD", c)], i, j)
                v = at(res[("anl", h, f"{L}mb/VGRD", c)], i, j)
                Z = at(res[("anl", h, f"{L}mb/HGT", c)], i, j)
                col(f"temperature_{L}hPa", None if T is None else T - 273.15)
                if u is None or v is None:
                    col(f"wind_speed_{L}hPa", None); col(f"wind_direction_{L}hPa", None)
                else:
                    ue, ve = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
                    col(f"wind_speed_{L}hPa", math.hypot(ue, ve) * KT)
                    col(f"wind_direction_{L}hPa", (math.degrees(math.atan2(-ue, -ve)) + 360) % 360)
                col(f"geopotential_height_{L}hPa", Z)
            col("sensible_heat_flux", fc("surface/SHTFL", i, j, h))
        out.append({"latitude": p["lat"], "longitude": p["lon"], "elevation": target if target is not None else ground_model,
                    "timezone": "America/Los_Angeles", "hourly": H})
    # LAX-DAG (mb), hourly, from the 06Z run's sea-level pressure
    grad = {}
    for h in hours:
        a_, b_ = fc("mean_sea_level/MSLMA", *ij_lax, h), fc("mean_sea_level/MSLMA", *ij_dag, h)
        if a_ is not None and b_ is not None:
            grad[h.strftime("%Y-%m-%dT%H")] = round((a_ - b_) / 100, 1)      # UTC hours, as the live gradient
    return {"day": d.isoformat(), "source": "NOAA HRRR (AWS hrrrzarr): hourly analyses + 06Z run", "points": [p["id"] for p in pts],
            "data": out, "grad": grad}


def main(a, b):
    """Every missing day from a to b (newest first); stops after MAX_MIN minutes (env) so a job can commit and end."""
    import os
    stop = time.time() + float(os.environ.get("MAX_MIN", "1e9")) * 60
    pts = points()
    d = date.fromisoformat(b)
    while d >= date.fromisoformat(a) and time.time() < stop:
        f = OUT / f"{d.year}" / f"{d.isoformat()}.json.gz"
        if not f.exists():
            t = time.time()
            try:
                rec = fetch_day(d, pts)
                f.parent.mkdir(parents=True, exist_ok=True)
                with gzip.open(f, "wt") as fh:
                    json.dump(rec, fh, separators=(",", ":"))
                print(f"{d}: {len(pts)} points, {time.time() - t:.0f} s", flush=True)
            except Exception as e:
                print(f"{d}: failed ({e!r}), left for the next run", flush=True)
        d -= timedelta(days=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
