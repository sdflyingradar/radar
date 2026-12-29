"""Late soaring at Soboba (Dec 28 report): wind from launch to 1,000 ft over it, into the hill at 8-16 mph, two hours in a row in the last three before sunset. The archive hours are LOCAL time. Paths are those of the analysis folder. 2021-2026: 29 % of days, 3 % in Dec/Jan, 50-60 % May-Aug. HRRR and RRFS both had it on Dec 28, 3-5 pm. Not built yet."""
import json,gzip,glob,math,sys,numpy as np
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,"pg-wx-dashboard/scripts"); import build_forecast as bf
TZ=ZoneInfo("America/Los_Angeles"); FT=3.28084; KT=1.15078
SITE={"soboba":(33.8223,-116.9588,2260,180,290),"whalesv":(32.6454,-116.8867,1600,190,270)}
LV=[1000,975,950,925,900,875,850,800,700]
def uv(d,s): return -s*math.sin(math.radians(d)),-s*math.cos(math.radians(d))
def ds(u,v): return (math.degrees(math.atan2(-u,-v))%360,math.hypot(u,v))
def sunset(d):   # local decimal hour, good to a few minutes
    n=d.timetuple().tm_yday; de=math.radians(-23.44*math.cos(2*math.pi*(n+10)/365)); la=math.radians(33.8)
    H=math.degrees(math.acos((math.sin(math.radians(-.83))-math.sin(la)*math.sin(de))/(math.cos(la)*math.cos(de))))
    B=2*math.pi*(n-81)/364; eq=9.87*math.sin(2*B)-7.53*math.cos(B)-1.5*math.sin(B)
    off=datetime(d.year,d.month,d.day,12,tzinfo=TZ).utcoffset().total_seconds()/3600
    return 12+H/15-eq/60+(-(-116.96)/15)+off
def hours(H,toff,site):
    la,lo,ft,d0,d1=SITE[site]; o={}
    for i,t in enumerate(H["time"]):
        lt=datetime.fromisoformat(t)      # both sources carry local clock time
        if not 10<=lt.hour<=20: continue
        g=lambda k:(H.get(k) or [None]*(i+1))[i]
        s,d,gu=g("wind_speed_10m"),g("wind_direction_10m"),g("wind_gusts_10m")
        if s is None or d is None: continue
        P=[(g(f"geopotential_height_{L}hPa"),g(f"wind_speed_{L}hPa"),g(f"wind_direction_{L}hPa")) for L in LV]
        P=sorted((z*FT,*uv(dd,sp*KT)) for z,sp,dd in P if None not in(z,sp,dd))
        if len(P)<4: continue
        z=[p[0] for p in P]; at=lambda h:(np.interp(h,z,[p[1] for p in P]),np.interp(h,z,[p[2] for p in P]))
        W=[ds(*at(ft+h)) for h in(0,500,1000,1500)]
        o[lt.strftime("%Y-%m-%d"),lt.hour]=dict(s=s*KT,d=d,g=(gu or 0)*KT,W=W,pr=g("precipitation") or 0)
    return o
def soar(x,d0,d1):    # the live rule's wind part
    if not d0<=x["d"]<=d1: return 0
    a0,a1,b1,b0=bf.SOAR_MPH; s=x["s"]; c=bf.clamp; r=c((s-a0)/(a1-a0)) if s<a1 else 1. if s<=b1 else c((b0-s)/(b0-b1))
    sp=x["g"]-s; return r*(c(1-(sp-bf.SOAR_SPREAD)/4) if sp>bf.SOAR_SPREAD else 1)
def late(day,o,site,lo=8,hi=16,need=2,cal=3):
    """a late soaring hour: the air from launch to 1,000 ft above blows into the hill at lo-hi mph, launch not against it, dry"""
    d0,d1=SITE[site][3:]; ss=sunset(day); D=day.strftime("%Y-%m-%d"); ok=[]
    for h in range(math.floor(ss)-cal+1,math.floor(ss)+1):
        x=o.get((D,h))
        if not x: continue
        w=x["W"][:3]
        if all(d0<=d<=d1 for d,_ in w) and lo<=np.mean([s for _,s in w])<=hi and max(s for _,s in w)<=18 and (d0<=x["d"]<=d1 or x["s"]<=3) and x["g"]<=15 and x["pr"]<.1: ok.append(h)
    run=[h for h in ok if h+1 in ok or h-1 in ok]; return run
def one(f):
    d=json.load(gzip.open(f)); return {s:hours(d["data"][d["points"].index(s)]["hourly"],0,s) for s in SITE if s in d["points"]}
if __name__=="__main__":
    raw=json.load(gzip.open("pg-wx-dashboard/data/archive/raw/2026-12-28.json.gz")); print(raw.get("generated") or list(raw)[:6])
    k=raw["sites"].index("soboba"); day=datetime(2026,12,28)
    for m,v in raw["det"].items():
        r=v[1][k] if v and v[1] else None
        if not r: continue
        o=hours(r["hourly"],r.get("utc_offset_seconds") or 0,"soboba"); print(m,"late soaring:",late(day,o,"soboba"))
        for h in range(12,18):
            x=o.get(("2026-12-28",h))
            if x: print("  ",h,f"launch {x['d']:.0f} {x['s']:.0f}g{x['g']:.0f}","| launch,+500,+1000,+1500:",[f"{a:.0f}/{b:.0f}" for a,b in x["W"]],f"live soar {soar(x,180,290):.2f}")
    F=sorted(glob.glob("hist/hrrr/*/*.json.gz")); O={s:{} for s in SITE}
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(one,F,chunksize=20):
            for s in r: O[s].update(r[s])
    import pickle; pickle.dump(O,open("sob.pkl","wb")); print(len(F),"files",F[0][-18:],F[-1][-18:])
