import sys,json,math
sys.path.insert(0,"/home/claude/pg-wx-dashboard/scripts/history"); sys.path.insert(0,"/home/claude/pg-wx-dashboard/scripts")
src=open("/home/claude/switch.py").read().split("def ev(")[0]; exec(src)
T={r[0]:r[1] for r in rows}
import replay as R, build_forecast as bf
from pathlib import Path; from datetime import date,timedelta
R.IN=Path("/home/claude/hist/hrrr")
F={}

def one(d):
    D=date.fromisoformat(d); recs=[R.load(D+timedelta(days=k)) for k in(-3,-2,-1,0,1)]
    if recs[3] is None: return None
    ids,data,grad=R.stitch([r for r in recs if r and r["points"]==recs[3]["points"]]); return ids,data,grad
def feats(d):
    ids,data,grad=one(d); g=bf.daily_gradient(grad); D=date.fromisoformat(d); nx=(D+timedelta(days=1)).isoformat(); pv=(D-timedelta(days=1)).isoformat()
    det=[data[ids.index(x)]["hourly"] for x in bf.REGIME_SITES]
    RF=bf.regime_features(det)
    for k in RF: RF[k]["grad"]=g.get(k)
    reg=bf.classify_days(RF); h=data[ids.index("lb")]["hourly"]; ix={t:i for i,t in enumerate(h["time"])}
    def w(hr,sp,di):
        t=datetime(D.year,D.month,D.day,hr,tzinfo=ZoneInfo("America/Los_Angeles")).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:00"); i=ix.get(t)
        return None if i is None or sp not in h or h[sp][i] is None else (round(h[sp][i],1),round(h[di][i]))
    gh={}
    for hr in(6,10,13,16):
        t=datetime(D.year,D.month,D.day,hr,tzinfo=ZoneInfo("America/Los_Angeles")).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H"); gh[hr]=grad.get(t)
    f=RF.get(d) or {}
    return dict(g=g.get(d),gn=g.get(nx),gp=g.get(pv),gh=gh,reg=reg.get(d),regn=reg.get(nx),s850=f.get("s850"),d850=f.get("d850"),sfc15=f.get("sfc15"),t850=f.get("t850"),
        s10={hr:w(hr,"wind_speed_10m","wind_direction_10m") for hr in(10,12,14,15)},l950={hr:w(hr,"wind_speed_925hPa","wind_direction_925hPa") for hr in(10,13,15)},l850={hr:w(hr,"wind_speed_850hPa","wind_direction_850hPa") for hr in(10,13,15)})
from datetime import datetime; from zoneinfo import ZoneInfo
if __name__=="__main__":
    ids,data,grad=one("2026-12-13"); print(list(data[0]["hourly"])[:40]); O={}
    for d,sw in sorted(T.items(),key=lambda x:(x[1] is None,x[0])):
        try: f=feats(d)
        except Exception as e: print(d,sw,"ERR",repr(e)[:100]); continue
        O[d]=dict(f,sw=sw); r=lambda v:None if v is None else round(v,1)
        print(d,"SW" if sw else "--",sw,"g",r(f["gp"]),r(f["g"]),r(f["gn"]),{k:r(v) for k,v in f["gh"].items()},f["reg"],"| next",f["regn"],"| 850",r(f["s850"]),r(f["d850"]),"| 15h",f["sfc15"] and [r(x) for x in f["sfc15"]],"| 10m",list(f["s10"].values()),"| 925",list(f["l950"].values()),"| 850h",list(f["l850"].values()))
    json.dump(O,open("/home/claude/swf.json","w"))
