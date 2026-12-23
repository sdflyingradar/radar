from windpick import *
sel=json.load(open("sel.json"))
Q=np.linspace(0,100,41); byid={q["id"]:q for q in out}
CL={"lb":"HF004","lagunahorse@0":"HF003"}
def truth(p,t):
    if p in CL:
        o=OBS[CL[p]].get(t); return None if not o or o[1] is None else (o[0],o[1])
    a=at((p,t),LAUNCH[p]+150); return a and (math.hypot(*a),math.degrees(math.atan2(-a[0],-a[1]))%360)
TT={p:{t:truth(p,t) for (pp,t) in ref if pp==p and 9<=int(t[11:13])<=16} for p in SN}
for p,s in CL.items(): TT[p]={t:truth(p,t) for t in OBS[s] if 9<=int(t[11:13])<=16}
TT={p:{t:x for t,x in d.items() if x} for p,d in TT.items()}
off=lambda d:20<=d<=140
def fit(s,p,cond):
    k=[t for t in TT[p] if t in OBS[s] and cond(TT[p][t][1])]
    if len(k)<60: return None
    a=np.array([OBS[s][t][0] for t in k]);b=np.array([TT[p][t][0] for t in k])
    qa=np.percentile(a,Q)+np.arange(41)*1e-6;qb=np.percentile(b,Q);e=np.interp(a,qa,qb)
    d=[abs((OBS[s][t][1]-TT[p][t][1]+180)%360-180) for t in k if OBS[s][t][1] is not None and TT[p][t][0]>=6]
    w=b>=np.percentile(b,80)
    return dict(n=len(k),r=round(np.corrcoef(a,b)[0,1],2),mae=round(abs(e-b).mean(),1),dir=round(np.mean(np.array(d)<=45),2) if d else None,ratio=round(float(np.median(a[w]/np.maximum(b[w],.1))),2))
north="ELFSD COHSD VHPSD CDVSD PCKSD RHSSD GAVSD JULSD HOSSD SSOSD CSPC1 BUBSD HP014 PAMSD PAMC1 CLNSD F8651 E9957 BMSSD CTMSD MGRSD".split()
D=lambda p,s:km(loc[p],META[s][2:4]) if p in loc else 99
for s in list(sel)+north:
    ps=sel.get(s) or [min(SN,key=lambda p:D(p,s))]
    if s in("BMSSD","CTMSD"): ps=["lagunahorse@0"]
    for p in ps:
        a,b=fit(s,p,lambda d:not off(d)),fit(s,p,off)
        print(f"{s:6}{META[s][0][:20]:21}{META[s][4]:5} {p:14}{D(p,s):5.1f}km ON",a and (a['n'],a['r'],a['mae'],a['dir'],a['ratio']),"OFF",b and (b['n'],b['r'],b['mae'],b['dir'],b['ratio']))
