import json,csv,gzip,glob,math,collections,numpy as np,pickle,os
from datetime import datetime,timezone,timedelta,date
from zoneinfo import ZoneInfo
LA=ZoneInfo("America/Los_Angeles"); H="/home/claude/hist/hrrr/2026/"
PTS=["torrey","lb","blossom","elsinore","soboba","otay","whalesv","lagunahorse@0","lagunahorse@1"]
LV=[1000,975,950,925,900,875,850,800,700]
if not os.path.exists("/home/claude/ref.pkl"):
    ref={};loc={};unit=None
    for f in sorted(glob.glob(H+"*.json.gz")):
        j=json.load(gzip.open(f))
        for p in PTS:
            if p not in j["points"]: continue
            d=j["data"][j["points"].index(p)]; h=d["hourly"]; loc[p]=(d["latitude"],d["longitude"],d.get("elevation"))
            for i,t in enumerate(h["time"]):
                hh=int(t[11:13])
                if not 8<=hh<=18: continue
                prof=[]
                e=(d.get("elevation") or 0)
                for l in LV:
                    z,s,a=(h[f"{k}_{l}hPa"][i] for k in("geopotential_height","wind_speed","wind_direction"))
                    if None not in(z,s,a): prof.append((z*3.28084,-s*math.sin(math.radians(a)),-s*math.cos(math.radians(a))))
                s,a=h["wind_speed_10m"][i],h["wind_direction_10m"][i]
                if s is None or len(prof)<5: continue
                prof=sorted(x for x in prof)
                ref[(p,t[:13])]=(s,a,h["wind_gusts_10m"][i],prof)
    print("sample",list(ref.items())[5]); pickle.dump((ref,loc),open("/home/claude/ref.pkl","wb"))
ref,loc=pickle.load(open("/home/claude/ref.pkl","rb")); print(loc,len(ref))
