import pickle,numpy as np
from collections import defaultdict
from datetime import datetime
from sob import *
O=pickle.load(open("sob.pkl","rb"))
def cnt(site,**k):
    o=O[site]; D=sorted({a for a,_ in o}); m=defaultdict(lambda:[0,0]); y=[0,0]; hit=set()
    for d in D:
        dt=datetime.strptime(d,"%Y-%m-%d"); r=late(dt,o,site,**k); m[dt.month][0]+=bool(r); m[dt.month][1]+=1
        if r: hit.add(d)
    return D,m,hit
for site in("soboba","whalesv"):
    print("\n",site)
    for nm,k in (("8-16 mph, 2 h",{}),("9-16, 2 h",dict(lo=9)),("8-14, 2 h",dict(hi=14))):
        D,m,hit=cnt(site,**k); print(f"{nm}: {len(hit)}/{len(D)} = {len(hit)/len(D):.0%} | by month",{a:f"{m[a][0]/m[a][1]:.0%}" for a in range(1,13) if m[a][1]})
o=O["soboba"]; D,m,hit=cnt("soboba")
# the live rule in the same hours, and 10-16
lv=set(); lt=set()
for d in D:
    a=sorted((soar(o[d,h],180,290) for h in range(10,17) if (d,h) in o),reverse=True)
    if len(a)>1 and np.mean(a[:2])>=.4: lv.add(d)
print("live soaring rule adds something (>=.4 in two hours 10-16):",f"{len(lv)/len(D):.0%}; both {len(lv&hit)}, late only {len(hit-lv)}, live only {len(lv-hit)}")
# why days fail
ws=defaultdict(int)
for d in D:
    if d in hit: continue
    dt=datetime.strptime(d,"%Y-%m-%d"); ss=math.floor(sunset(dt)); x=[o[d,h] for h in range(ss-2,ss+1) if (d,h) in o]
    if not x: ws["none"]+=1; continue
    w=[ds(*np.mean([uv(*q) for q in y["W"][:3]],0)) for y in x]; s=np.mean([a[1] for a in w]); 
    ws["wrong way" if sum(180<=a[0]<=290 for a in w)<2 else "too weak" if s<8 else "too strong" if s>16 else "gusts over 15" if max(y["g"] for y in x)>15 else "other"]+=1
print(dict(ws))
print("Nov-Feb hits per winter:",{y:sum(1 for h in hit if h[:4]==str(y) and h[5:7] in("01","02","11","12")) for y in range(2021,2027)}, "recent",sorted(hit)[-12:])
import csv
F=list(csv.DictReader(open("pg-wx-dashboard/data/flights.csv"))); print(len(F),list(F[0]))
from collections import Counter
key=next((k for k in F[0] if k in("site","site_id")),None); print(Counter(f[key] for f in F).most_common(14) if key else F[0])
S=[f for f in F if key and f[key]=="soboba"]; print(len(S),S[:3])
