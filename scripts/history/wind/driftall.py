import sys,re,math,glob,json; sys.path.insert(0,"/home/claude")
import numpy as np, collections
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
LA=ZoneInfo("America/Los_Angeles")
S={"lb":(32.982,-117.117),"blossom":(32.916,-116.83),"horse":(32.775,-116.478),"laguna":(32.89,-116.45),"elsinore":(33.62,-117.41),"soboba":(33.82,-116.96),"otay":(32.59,-116.89),"whalesv":(32.69,-116.89)}
files=set(glob.glob("/home/claude/igc/**/*.igc",recursive=True))|set(glob.glob("/mnt/user-data/uploads/**/*.igc",recursive=True))
DR=[];seen=set()
for f in files:
    L=open(f,errors="ignore").read().splitlines(); d=next((re.search(r"(\d{2})(\d{2})(\d{2})",l) for l in L if l.startswith("HFDTE")),None)
    if not d or d[3]!="26": continue
    P=[]
    for l in L:
        m=re.match(r"B(\d\d)(\d\d)(\d\d)(\d\d)(\d{5})N(\d{3})(\d{5})WA(\d{5})(\d{5})",l)
        if m: P.append((int(m[1])*3600+int(m[2])*60+int(m[3]),int(m[4])+int(m[5])/60000,-int(m[6])-int(m[7])/60000,int(m[9])))
    if len(P)<300: continue
    P=np.array(P,float); P[:,0]+=np.cumsum(np.r_[0,(np.diff(P[:,0])<-40000)*86400]); la,lo=P[len(P)//10,1:3]
    site=min(S,key=lambda s:math.hypot(S[s][0]-la,(S[s][1]-lo)*.84)); 
    if math.hypot(S[site][0]-la,(S[site][1]-lo)*.84)>.08: continue
    k0=(f"20{d[3]}-{d[2]}-{d[1]}",site,int(P[0,0]//600)); 
    if k0 in seen: continue
    seen.add(k0)
    t=P[:,0]; tg=np.arange(t[0],t[-1]); 
    x=np.interp(tg,t,P[:,2]*111320*.84);y=np.interp(tg,t,P[:,1]*111200);z=np.interp(tg,t,P[:,3])*3.28084
    k=5;vx=(x[k:]-x[:-k])/k;vy=(y[k:]-y[:-k])/k
    B=datetime(2026,int(d[2]),int(d[1]),tzinfo=timezone.utc).timestamp()
    for i in range(20,len(vx)-90,30):
        s=slice(i,i+80);A=np.c_[2*vx[s],2*vy[s],np.ones(80)];c,*_=np.linalg.lstsq(A,vx[s]**2+vy[s]**2,rcond=None);r=math.sqrt(max(0,c[2]+c[0]**2+c[1]**2))
        hd=np.unwrap(np.arctan2(vy[s]-c[1],vx[s]-c[0]))
        if np.ptp(hd)>5 and 7<r<14 and np.std(np.hypot(vx[s]-c[0],vy[s]-c[1]))<1.8 and math.hypot(x[i]-S[site][1]*111320*.84,y[i]-S[site][0]*111200)<4000:
            DR.append((site,datetime.fromtimestamp(B+tg[i+40],LA).strftime("%Y-%m-%dT%H"),c[0]*2.237,c[1]*2.237,z[i+40]))
from windpick import *
sel=json.load(open("/home/claude/sel.json")); CLUB={"lb":"HF004","blossom":"HF005","horse":"HF003"}; PT={"horse":"lagunahorse@0","laguna":"lagunahorse@1"}
H=collections.defaultdict(list)
for s,t,u,v,z in DR: H[(s,t)].append((u,v,z))
E=collections.defaultdict(list)
for (s,t),L in sorted(H.items()):
    if len(L)<4: continue
    u,v=np.median([l[0] for l in L]),np.median([l[1] for l in L]); w=math.hypot(u,v); d=(math.degrees(math.atan2(-u,-v)))%360; z=np.median([l[2] for l in L])
    p=PT.get(s,s); a=at((p,t),z); m=math.hypot(*a) if a else None; md=(math.degrees(math.atan2(-a[0],-a[1])))%360 if a else None
    c=OBS.get(CLUB.get(s,""),{}).get(t); st={i:OBS[i].get(t) for i in sel if p in sel[i]}
    print(s,t,"n",len(L),"alt",round(z),"DRIFT",round(w,1),round(d),"| HRRR",m and round(m,1),md and round(md),"| club",c and (c[0],c[1],c[3]),"|",{i:(o[0],o[1]) for i,o in st.items() if o})
    E["hrrr"].append((w,m,d,md)); 
    if c: E["club"].append((w,c[0],d,c[1]))
for k,L in E.items():
    L=[l for l in L if l[1] is not None]; a=np.array([l[0] for l in L]);b=np.array([l[1] for l in L]); dd=[abs((l[3]-l[2]+180)%360-180) for l in L if l[3] is not None and l[0]>=4]
    print(k,"hours",len(L),"corr",round(np.corrcoef(a,b)[0,1],2),"MAE",round(abs(a-b).mean(),1),"bias",round((b-a).mean(),1),"dir err median",round(np.median(dd)) if dd else None)
