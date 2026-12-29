"""Questions about the station corrections and the lapse rate, 2026 data (run from the folder that holds rec/, hist/ and the clone).
1. Correction vs distance from the coast: below 2,000 ft (54 stations) r 0.89 in Jun-Aug, 0.86 Mar-Apr, 0.81 Oct-Nov, 0.40 Dec-Jan.
   Over all heights it hides (r 0.0) because inland stations are also higher (r 0.81) and height lowers the correction.
2. Summer spread: inversions > 1 C below 1,800 m in 92-95 % of midday SAN climbs Jun-Aug (16-27 % Dec-Jan); easterly at 4-7k ft
   only 10-25 % (Nov-Jan 45-57 %). Low stations' summer corrections rest on the few climbs without an inversion.
3. Midday lapse 700-5,600 ft against SAN aircraft, 350 days (daily means, HRRR at LB): stations r 0.85, typical spread 0.74; HRRR r 0.98, 0.34.
   NOT a fair forecast test: this HRRR profile is the hourly analysis, which already takes in aircraft data.
4. A big disagreement says nothing about a bad HRRR day: it is the stations that are off (HRRR closer on 97 % of the most different days).
   Corrected Dec 28: the first version read the archive's local hours as UTC (r 0.96, 0.45, "flags weakly").
"""
import json,glob,gzip,math,os,numpy as np
from collections import defaultdict
from datetime import datetime,timedelta,timezone
np.set_printoptions(precision=2,suppress=True)
FT=3.28084
C=json.load(open("pg-wx-dashboard/data/lapse_corr.json"))["stations"]; ST=json.load(open("pg-wx-dashboard/scripts/live/stations.json"))
coast=[(33.20,-117.39),(33.12,-117.33),(33.04,-117.295),(32.96,-117.267),(32.93,-117.26),(32.85,-117.275),(32.75,-117.255),(32.67,-117.245),(32.62,-117.14),(32.53,-117.124),(33.38,-117.60),(33.46,-117.70)]
def dc(a,o):
    best=1e9; cs=sorted(coast)
    for (a1,o1),(a2,o2) in zip(cs,cs[1:]):
        k=math.cos(math.radians(a)); X=lambda p:((p[1]-o)*111.3*k,(p[0]-a)*111.2)
        x1,y1=X((a1,o1)); x2,y2=X((a2,o2)); dx,dy=x2-x1,y2-y1; t=max(0,min(1,-(x1*dx+y1*dy)/(dx*dx+dy*dy))); best=min(best,math.hypot(x1+t*dx,y1+t*dy))
    return best
print("== 1. midday offset (12-13 h) vs distance from coast / height, kept stations")
K=[s for s in C if C[s].get("keep") and s in ST]; D=np.array([dc(ST[s]["lat"],ST[s]["lon"]) for s in K]); E=np.array([ST[s]["ft"] for s in K])
print("n",len(K),"r(dist,height)",np.corrcoef(D,E)[0,1].round(2))
def off(s,m):
    o=C[s]["offm"].get(str(m)); 
    return np.mean([o[h] for h in("12","13") if h in o]) if o and ("12" in o or "13" in o) else np.nan
for nm,ms in (("Dec-Jan",(12,1)),("Mar-Apr",(3,4)),("Jun-Aug",(6,7,8)),("Oct-Nov",(10,11))):
    y=np.array([np.nanmean([off(s,m) for m in ms]) for s in K]); ok=np.isfinite(y); A=np.c_[D[ok]/10,E[ok]/1000,np.ones(ok.sum())]
    b=np.linalg.lstsq(A,y[ok],rcond=None)[0]; r2=1-((y[ok]-A@b)**2).sum()/((y[ok]-y[ok].mean())**2).sum()
    print(nm,"n",ok.sum(),"r dist",np.corrcoef(D[ok],y[ok])[0,1].round(2),"r height",np.corrcoef(E[ok],y[ok])[0,1].round(2),"| joint: per 10 km",b[0].round(2),"per 1000 ft",b[1].round(2),"R2",round(r2,2))
    lo=ok&(E<2000); print("   below 2000 ft n",lo.sum(),"r dist",np.corrcoef(D[lo],y[lo])[0,1].round(2)," by dist <12,12-25,25-40,>40 km:",[f"{np.median(y[ok&(D>=a)&(D<b2)]):.1f}({(ok&(D>=a)&(D<b2)).sum()})" for a,b2 in((0,12),(12,25),(25,40),(40,99))]," by ft <1k,1-2k,2-4k,>4k:",[f"{np.median(y[ok&(E>=a)&(E<b2)]):.1f}({(ok&(E>=a)&(E<b2)).sum()})" for a,b2 in((0,1000),(1000,2000),(2000,4000),(4000,9999))])
def pac(t): return t-timedelta(hours=7 if datetime(2026,3,8,10)<=t<datetime(2026,11,1,9) else 8)
def lap(lev):
    q=[(z,t) for z,t in lev if 213<=z<=1707]
    if len(q)<4 or max(z for z,_ in q)-min(z for z,_ in q)<1000: return None
    z,t=np.array(sorted(q)).T; g=np.arange(max(213,z[0]),min(1707,z[-1]),50); return -np.polyfit(g,np.interp(g,z,t),1)[0]*304.8
def inv(lev,by=1.0,top=1800):
    lo=None;m=0
    for z,t in sorted(lev):
        if z>top: break
        lo=t if lo is None else min(lo,t); m=max(m,t-lo)
    return m
ac=defaultdict(list); ivm=defaultdict(list); wde=defaultdict(list)
for f in sorted(glob.glob("rec/profiles/*.json")):
    for p in json.load(open(f)):
        if p["ap"]!="SAN": continue
        L=[(a[0],a[1]) for a in p["lev"] if a[0] is not None and a[1] is not None]; t=pac(datetime.strptime(p["t"],"%Y-%m-%dT%H:%MZ"))
        if not 11<=t.hour<=15: continue
        ivm[t.month].append(inv(L)); v=lap(L)
        if v is not None and -8<v<4: ac[t.strftime("%Y-%m-%dT%H")].append(v)
        w=[(a[2],a[3]) for a in p["lev"] if 1200<=a[0]<=2200 and a[2] is not None and a[3]]
        if w: wde[t.month].append(np.mean([20<=d<=140 for d,_ in w])>.5)
print("\n== 2. month: aircraft climbs 11-15 h, share with inversion >1C below 1800 m, median strength when present, share easterly at 4-7k ft | spread (IQR) of midday offsets, median")
for m in range(1,13):
    a=np.array(ivm[m]); y=np.array([off(s,m) for s in K]); y=y[np.isfinite(y)]
    print(m,len(a),f"inv {np.mean(a>1):.2f} strength {np.median(a[a>1]) if (a>1).any() else 0:.1f} east {np.mean(wde[m]):.2f} | IQR {np.percentile(y,75)-np.percentile(y,25):.1f} med {np.median(y):.1f} n {len(y)}")
print("   by height, Jun-Aug IQR/median:",[(a,b2,round(float(np.median(q)),1),round(float(np.percentile(q,75)-np.percentile(q,25)),1),len(q)) for a,b2 in((0,1000),(1000,2000),(2000,3500),(3500,9999)) for q in [np.array([v for s,e in zip(K,E) if a<=e<b2 for v in [np.nanmean([off(s,m) for m in(6,7,8)])] if np.isfinite(v)])] if len(q)])
json.dump({k:float(np.median(v)) for k,v in ac.items()},open("ac.json","w"))
# 3. HRRR
hr={}
for f in sorted(glob.glob("hist/hrrr/2026/*.json.gz")):
    d=json.load(gzip.open(f))
    for site in("torrey","lb"):
        H=d["data"][d["points"].index(site)]["hourly"]
        for i,t in enumerate(H["time"]):
            lt=datetime.fromisoformat(t)   # the HRRR archive is in local time already
            if not 11<=lt.hour<=15: continue
            L=[(H[f"geopotential_height_{p}hPa"][i],H[f"temperature_{p}hPa"][i]) for p in(1000,975,950,925,900,875,850,800,700)]
            L=[(a,b) for a,b in L if a is not None and b is not None]
            if len(L)<6: continue
            z,tt=np.array(sorted(L)).T; g=np.arange(max(213,z[0]),1707,50); hr[(site,lt.strftime("%Y-%m-%dT%H"))]=-np.polyfit(g,np.interp(g,z,tt),1)[0]*304.8
S=json.load(open("rec/lapse_history.json"))["hourly"]; A={k:np.median(v) for k,v in ac.items()}
print("\n== 3. lapse 700-5600 ft, 11-15 h: stations and HRRR against aircraft (hours, then daily means)")
def cmp(keys,nm):
    a=np.array([A[k] for k in keys]); s=np.array([S[k] for k in keys]); 
    for site in("torrey","lb"):
        h=np.array([hr[(site,k)] for k in keys]); days=[k[:10] for k in keys]; u=sorted(set(days)); ix=[[i for i,d in enumerate(days) if d==x] for x in u]
        dm=lambda v:np.array([v[i].mean() for i in ix])
        for lab,(aa,ss,hh) in (("hours",(a,s,h)),("days",(dm(a),dm(s),dm(h)))):
            es,eh=ss-aa,hh-aa; X=np.c_[hh,ss,np.ones(len(aa))]; b=np.linalg.lstsq(X,aa,rcond=None)[0]
            print(f"{nm} {site:6} {lab:5} n {len(aa)} | r station {np.corrcoef(aa,ss)[0,1]:.2f} HRRR {np.corrcoef(aa,hh)[0,1]:.2f} | bias st {es.mean():+.2f} HRRR {eh.mean():+.2f} | sd st {es.std():.2f} HRRR {eh.std():.2f} | does (st-HRRR) point to HRRR's error: r {np.corrcoef(ss-hh,aa-hh)[0,1]:.2f}; partial r {np.corrcoef(ss-np.poly1d(np.polyfit(hh,ss,1))(hh),aa-np.poly1d(np.polyfit(hh,aa,1))(hh))[0,1]:.2f}; best mix HRRR {b[0]:.2f} st {b[1]:.2f} resid {(aa-X@b).std():.2f} vs HRRR only {(aa-np.poly1d(np.polyfit(hh,aa,1))(hh)).std():.2f}")
keys=sorted(k for k in A if k in S and S[k] is not None and ("lb",k) in hr and ("torrey",k) in hr); cmp(keys,"all")
cmp([k for k in keys if k[5:7] in("10","11","12","01","02","03")],"Oct-Mar"); cmp([k for k in keys if k[5:7] in("04","05","06","07","08","09")],"Apr-Sep")
print("\n== 4. flag test, daily means, HRRR at LB, seasonal bias of both removed")
days=defaultdict(list)
for k in keys: days[k[:10]].append((A[k],S[k],hr[("lb",k)]))
U=sorted(days); M=np.array([np.mean(days[d],0) for d in U]); mo=np.array([d[5:7] for d in U])
s=M[:,1]-M[:,0]; h=M[:,2]-M[:,0]
for m in set(mo): s[mo==m]-=s[mo==m].mean(); h[mo==m]-=h[mo==m].mean()
g=np.abs(s-h); o=np.argsort(g); n=len(o)//4
for q in range(4):
    i=o[q*n:(q+1)*n if q<3 else None]; print(f"disagreement {g[i].min():.2f}-{g[i].max():.2f}: n {len(i)} HRRR typical miss {np.abs(h[i]).mean():.2f}, station miss {np.abs(s[i]).mean():.2f}, HRRR closer {np.mean(np.abs(h[i])<np.abs(s[i])):.2f}, HRRR off >0.6: {np.mean(np.abs(h[i])>.6):.2f}")
