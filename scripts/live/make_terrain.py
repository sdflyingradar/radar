"""One-off: San Diego County terrain for the live lapse-rate map. Ground heights on a ~1 km grid (Open-Meteo
elevation API, Copernicus 90 m DEM; ~75 requests, once), turned into height-band polygons and contour lines.
Writes data/terrain/sd_contours.json."""
import json, time, urllib.request
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LA0, LA1, LO0, LO1, STEP = 32.52, 33.26, -117.36, -116.30, 0.01
lats = np.round(np.arange(LA0, LA1 + 1e-9, STEP), 4)
lons = np.round(np.arange(LO0, LO1 + 1e-9, STEP), 4)
pts = [(la, lo) for la in lats for lo in lons]
el = []
for k in range(0, len(pts), 100):
    chunk = pts[k:k + 100]
    url = ("https://api.open-meteo.com/v1/elevation?latitude=" + ",".join(str(p[0]) for p in chunk)
           + "&longitude=" + ",".join(str(p[1]) for p in chunk))
    for tries in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sdflyingradar terrain"}), timeout=60) as r:
                el += json.loads(r.read())["elevation"]
            break
        except Exception as e:  # noqa: BLE001
            print("retry", k, e); time.sleep(20)
    else:
        raise SystemExit("elevation fetch failed")
    time.sleep(0.4)
Z = np.array(el, dtype=float).reshape(len(lats), len(lons)) * 3.28084
Z[Z < 0] = 0
print("grid", Z.shape, "max ft", Z.max())

FILL = [0, 500, 1000, 1500, 2000, 3000, 4000, 5000, 7000]     # height bands, ft
LINES = [500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 5500, 6000]


def rnd(path):
    v = path.vertices
    out, last = [], None
    for la, lo in zip(v[:, 1], v[:, 0]):
        p = (round(float(la), 4), round(float(lo), 4))
        if p != last:
            out.append(p); last = p
    return out


def simplify(pts, tol=0.0025):
    """Ramer-Douglas-Peucker in degrees (~250 m)"""
    if len(pts) < 4:
        return pts
    a, b = np.array(pts[0]), np.array(pts[-1])
    d = b - a; n = np.hypot(*d) or 1e-12
    arr = np.array(pts)
    dist = np.abs(np.cross(d, arr - a)) / n if np.hypot(*d) > 0 else np.hypot(*(arr - a).T)
    i = int(np.argmax(dist))
    if dist[i] > tol:
        return simplify(pts[:i + 1], tol)[:-1] + simplify(pts[i:], tol)
    return [pts[0], pts[-1]]


X, Y = np.meshgrid(lons, lats)
fig = plt.figure()
cf = plt.contourf(X, Y, Z, levels=FILL)
bands = []
for lv, segs in zip(FILL, cf.allsegs):
    polys = [simplify([(round(float(y), 4), round(float(x), 4)) for x, y in s]) for s in segs if len(s) >= 4]
    polys = [p for p in polys if len(p) >= 4]
    bands.append({"from_ft": lv, "polys": polys})
cl = plt.contour(X, Y, Z, levels=LINES)
lines = []
for lv, segs in zip(LINES, cl.allsegs):
    ls = [simplify([(round(float(y), 4), round(float(x), 4)) for x, y in s]) for s in segs if len(s) >= 6]
    lines.append({"ft": lv, "lines": [l for l in ls if len(l) >= 3]})
out = {"box": [LA0, LA1, LO0, LO1], "source": "Copernicus DEM via Open-Meteo elevation API", "bands": bands, "lines": lines}
json.dump(out, open("data/terrain/sd_contours.json", "w"), separators=(",", ":"))
import os
print("wrote", os.path.getsize("data/terrain/sd_contours.json"), "bytes;", sum(len(b["polys"]) for b in bands), "polygons,", sum(len(l["lines"]) for l in lines), "lines")
