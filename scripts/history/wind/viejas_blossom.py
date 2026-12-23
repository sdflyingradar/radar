import re
from windpick import *
V=[s for s in OBS if re.search("VIEJAS|BLOSSOM|EL CAP|CAPITAN",(META[s][0] or "").upper()) or s in("BVYSD","HF005","SQTSD")]
near=[s for s in OBS if km((32.845,-116.70),META[s][2:4])<=6 and s not in V and len(OBS[s])>300]
src=open("/home/claude/venturi.py").read(); src=re.sub(r'^C=".*"\.split\(\)',"C=V+near",src,flags=re.M).replace("from windpick import *","")
for s in V+near: print(s,META[s],len(OBS[s]),"km to blossom",round(km(loc["blossom"],META[s][2:4]),1))
exec(src)
for a in V:
    o=[(t,x) for t,x in OBS[a].items() if x[1] is not None and x[0]>=4]; h=np.histogram([x[1] for t,x in o],bins=np.arange(-22.5,360,45) if 0 else [0,45,90,135,180,225,270,315,360])[0]
    w=[x[0] for t,x in OBS[a].items() if 11<=int(t[11:13])<=16]
    print(a,"dirs >=4 mph per 45deg from N:",(h/max(1,sum(h))).round(2),"midday median",np.median(w).round(1),"months",sorted({t[:7] for t in OBS[a]})[:1],sorted({t[:7] for t in OBS[a]})[-1:])
for a in V:
    T=[t for t in OBS["HF005"] if t in OBS[a] and OBS["HF005"][t][1] is not None and OBS[a][t][1] is not None]
    if a!="HF005" and len(T)>60:
        x=np.array([OBS["HF005"][t][0] for t in T]);y=np.array([OBS[a][t][0] for t in T]);print("El Cap vs",a,len(T),"r",np.corrcoef(x,y)[0,1].round(2),"El Cap/other median",np.median(x).round(1),np.median(y).round(1))
