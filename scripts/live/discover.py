"""One-off station inventory for a live lapse-rate page: which weather stations each public source has in San
Diego County (coast to the Lagunas), with heights and how fresh their data is. Writes out/ for a run artifact."""
import json, os, re, sys, time, urllib.request, urllib.parse

BOX = dict(s=32.53, n=33.50, w=-117.40, e=-116.20)   # Otay/Tijuana line to Fallbrook, coast to east of the Lagunas
UA = {"User-Agent": "sdflyingradar station inventory (github.com/sdflyingradar/radar)", "Accept": "application/geo+json, application/json, text/html"}
OUT = "out"; os.makedirs(OUT, exist_ok=True)
log = []


def get(url, timeout=40):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get("content-type", ""), r.read()


def save(name, body):
    open(os.path.join(OUT, name), "wb").write(body if isinstance(body, bytes) else body.encode())


def inbox(lat, lon):
    return BOX["s"] <= lat <= BOX["n"] and BOX["w"] <= lon <= BOX["e"]


def try_(label, fn):
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        log.append(f"{label}: FAILED {type(e).__name__}: {str(e)[:200]}")


# 1. NWS (api.weather.gov): stations in CA, keep the box, then check a latest observation for each
def nws():
    url, rows, pages = "https://api.weather.gov/stations?state=CA&limit=500", [], 0
    while url and pages < 40:
        st, ct, b = get(url); j = json.loads(b); pages += 1
        for f in j.get("features", []):
            lon, lat = f["geometry"]["coordinates"][:2]
            if inbox(lat, lon):
                p = f["properties"]
                rows.append({"id": p["stationIdentifier"], "name": p["name"], "lat": lat, "lon": lon,
                             "elev_m": (p.get("elevation") or {}).get("value")})
        url = (j.get("pagination") or {}).get("next")
        if not j.get("features"):
            break
    for r in rows:
        try:
            st, ct, b = get(f"https://api.weather.gov/stations/{r['id']}/observations/latest", timeout=20)
            p = json.loads(b)["properties"]
            r["latest"] = p.get("timestamp"); r["t_c"] = (p.get("temperature") or {}).get("value")
            r["wind_kmh"] = (p.get("windSpeed") or {}).get("value")
        except Exception as e:  # noqa: BLE001
            r["latest"] = f"err {str(e)[:60]}"
        time.sleep(0.2)
    save("nws.json", json.dumps(rows, indent=1))
    log.append(f"NWS: {len(rows)} stations in the box ({pages} pages)")


# 2. WIFIRE firemap (UCSD SDSC): aggregates SDG&E, HPWREN, RAWS and others
def wifire():
    q = urllib.parse.urlencode({"selection": "boundingBox", "minLat": BOX["s"], "maxLat": BOX["n"],
                                "minLon": BOX["w"], "maxLon": BOX["e"], "observable": "temperature", "frequency": "latest"})
    for base in ("https://firemap.sdsc.edu/pylaski/stations/data", "https://firemap.sdsc.edu/pylaski/stations"):
        try:
            st, ct, b = get(f"{base}?{q}")
            save("wifire_" + base.rsplit("/", 1)[1] + ".json", b)
            j = json.loads(b); feats = j.get("features", [])
            nets = {}
            for f in feats:
                p = f.get("properties", {}); nets[p.get("wifireUid", "").split("_")[0] or p.get("network", "?")] = nets.get(p.get("wifireUid", "").split("_")[0] or p.get("network", "?"), 0) + 1
            log.append(f"WIFIRE {base}: {st} {ct}, {len(feats)} features, networks {nets}")
        except Exception as e:  # noqa: BLE001
            log.append(f"WIFIRE {base}: FAILED {type(e).__name__}: {str(e)[:200]}")


# 3. HPWREN sensor pages (mountain-top stations)
def hpwren():
    for u in ("https://www.hpwren.ucsd.edu/cameras/sensors.html", "https://hpwren.ucsd.edu/Sensors/", "https://www.hpwren.ucsd.edu/a_and_d.html"):
        try:
            st, ct, b = get(u); name = "hpwren_" + re.sub(r"\W+", "_", u.split("//")[1])[:60] + ".html"; save(name, b)
            links = sorted(set(re.findall(rb'(?:src|href)=["\']([^"\']+)', b)))[:200]
            log.append(f"HPWREN {u}: {st} {ct} {len(b)} bytes, {len(links)} links -> {name}")
        except Exception as e:  # noqa: BLE001
            log.append(f"HPWREN {u}: FAILED {type(e).__name__}: {str(e)[:200]}")


# 4. SDG&E public weather site
def sdge():
    for u in ("https://weather.sdgeweather.com/", "https://www.sdgeweather.com/", "https://sdgeweather.com/"):
        try:
            st, ct, b = get(u); save("sdge_" + re.sub(r"\W+", "_", u.split("//")[1])[:40] + ".html", b)
            log.append(f"SDG&E {u}: {st} {ct} {len(b)} bytes")
        except Exception as e:  # noqa: BLE001
            log.append(f"SDG&E {u}: FAILED {type(e).__name__}: {str(e)[:200]}")


# 5. CWOP / citizen stations via MADIS public surface dump is large; just record that it exists
try_("NWS", nws); try_("WIFIRE", wifire); try_("HPWREN", hpwren); try_("SDGE", sdge)


def dump():
    """Print what was found into the run log (artifacts can't always be fetched)."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    try:
        rows = json.load(open(os.path.join(OUT, "nws.json")))
        fresh = 0
        print("=== NWS rows: id | elev_m | lat | lon | age_h | t_c | name")
        for r in sorted(rows, key=lambda r: -(r.get("elev_m") or 0)):
            age = None
            try:
                age = (now - datetime.fromisoformat(r["latest"].replace("Z", "+00:00"))).total_seconds() / 3600
            except Exception:  # noqa: BLE001
                pass
            if age is not None and age < 3:
                fresh += 1
            print(f"NWSROW|{r['id']}|{r.get('elev_m')}|{r['lat']:.3f}|{r['lon']:.3f}|{'' if age is None else round(age,1)}|{r.get('t_c')}|{r['name'][:40]}")
        print(f"NWS fresh (<3 h): {fresh} of {len(rows)}")
    except Exception as e:  # noqa: BLE001
        print("NWS dump failed", e)
    try:
        j = json.load(open(os.path.join(OUT, "wifire_stations.json")))
        f0 = j["features"][0]
        print("=== WIFIRE sample:", json.dumps(f0)[:800])
        for f in j["features"]:
            p = f.get("properties", {}); c = f.get("geometry", {}).get("coordinates", [None, None])
            print("WFROW|" + "|".join(str(x) for x in (p.get("wifireUid") or p.get("stid") or p.get("id"), p.get("elevation"),
                  c[1], c[0], p.get("description") or p.get("name"), p.get("source") or p.get("network") or p.get("provider"))))
    except Exception as e:  # noqa: BLE001
        print("WIFIRE dump failed", e)
    for fn in os.listdir(OUT):
        if fn.endswith(".html"):
            b = open(os.path.join(OUT, fn), "rb").read().decode("utf-8", "replace")
            txt = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", b))
            txt = re.sub(r"\s+", " ", txt)
            links = sorted(set(re.findall(r'(?:src|href)=["\']([^"\']+)', b)))
            print(f"=== {fn}: TEXT {txt[:1500]}")
            print(f"=== {fn}: LINKS {links[:80]}")


dump()
save("log.txt", "\n".join(log) + "\n")
print("\n".join(log))
