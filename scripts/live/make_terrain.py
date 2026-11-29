"""One-off: San Diego County terrain for the live lapse-rate map. Ground heights from the public AWS terrain tiles
(Terrarium PNG, zoom 10, about 150 m; a dozen files, no key), sampled on a ~1 km grid and turned into height-band
polygons and contour lines. Writes data/terrain/sd_contours.json."""
import io, json, math, urllib.request
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LA0, LA1, LO0, LO1, STEP, ZM = 32.50, 33.50, -117.40, -116.05, 0.01, 10
lats = np.round(np.arange(LA0, LA1 + 1e-9, STEP), 4)
lons = np.round(np.arange(LO0, LO1 + 1e-9, STEP), 4)
n = 2 ** ZM
fx = lambda lo: (lo + 180) / 360 * n
fy = lambda la: (1 - math.log(math.tan(math.pi / 4 + math.radians(la) / 2)) / math.pi) / 2 * n
tiles = {}
def tile(x, y):
    if (x, y) not in tiles:
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{ZM}/{x}/{y}.png"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sdflyingradar terrain"}), timeout=60) as r:
            a = np.asarray(Image.open(io.BytesIO(r.read())).convert("RGB"), dtype=float)
        tiles[(x, y)] = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768     # metres
    return tiles[(x, y)]
el = []
for la in lats:
    for lo in lons:
        X, Y = fx(lo), fy(la)
        t = tile(int(X), int(Y))
        el.append(t[min(255, int((Y % 1) * 256)), min(255, int((X % 1) * 256))])
print("tiles", len(tiles))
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
    dist = np.abs(d[0] * (arr[:, 1] - a[1]) - d[1] * (arr[:, 0] - a[0])) / n if np.hypot(*d) > 0 else np.hypot(*(arr - a).T)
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
import os
os.makedirs("data/terrain", exist_ok=True)
json.dump(out, open("data/terrain/sd_contours.json", "w"), separators=(",", ":"))
import os
print("wrote", os.path.getsize("data/terrain/sd_contours.json"), "bytes;", sum(len(b["polys"]) for b in bands), "polygons,", sum(len(l["lines"]) for l in lines), "lines")
