import re,json,io,contextlib
from windpick import *
B=json.load(open("/home/claude/balloons_2026.json")); print("balloons",len(B))
S=json.load(open("/home/claude/pg-wx-dashboard/data/wind_stations.json"))["stations"]; UTC=timezone.utc
hrs={d:d+"T00" for d in B}; want=set(B)
O=collections.defaultdict(dict)
for f in sorted(glob.glob("/home/claude/wd/wind_*.csv.gz")):
    for r in csv.DictReader(gzip.open(f,"rt")):
        h=r["hour_utc"]
        if h[11:13] in("23","00") and r["dir"]!="":
            D=datetime.strptime(h,"%Y-%m-%dT%H"); d=(D+timedelta(hours=1)).strftime("%Y-%m-%d") if h[11:13]=="23" else h[:10]
            if d in want: O[r["id"]].setdefault(d,[]).append((float(r["mph"]),float(r["dir"])))
def bal(d,ft):
    L=B[d]; z=[l[0]*3.28084 for l in L]; u=[-l[2]*KT*math.sin(math.radians(l[1])) for l in L]; v=[-l[2]*KT*math.cos(math.radians(l[1])) for l in L]
    if len(z)<4 or z[-1]<ft: return None
    z0=max(ft,z[0]+100); return np.interp(z0,z,u),np.interp(z0,z,v)
def cmp_(s,agl=150):
    ft=(META[s][4] or 0)+agl; X=[]
    for d,l in O[s].items():
        b=bal(d,ft)
        if not b: continue
        u=np.mean([-a*math.sin(math.radians(q)) for a,q in l]);v=np.mean([-a*math.cos(math.radians(q)) for a,q in l])
        X.append((*b,u,v))
    if len(X)<(80 if len(B)>150 else 22): return None
    X=np.array(X);bs=np.hypot(X[:,0],X[:,1]);ss=np.hypot(X[:,2],X[:,3]);k=bs>=5
    dd=np.degrees(np.angle((X[:,2]+1j*X[:,3])*np.conj(X[:,0]+1j*X[:,1])))
    p,q=X[:,0]+1j*X[:,1],X[:,2]+1j*X[:,3]; vc=abs(np.sum(q*np.conj(p)))/math.sqrt(np.sum(abs(p)**2)*np.sum(abs(q)**2))
    return dict(n=len(X),r=np.corrcoef(bs,ss)[0,1],ratio=np.median(ss[k]/bs[k]),dir=np.median(dd[k])*-1,w45=np.mean(abs(dd[k])<=45),over=np.mean(ss[k]>1.2*bs[k]),nk=int(k.sum()),vc=vc)
if __name__=="__main__":
    M=META["KNKX"][2:4]; A={}
    for s in O:
        if s in META and META[s][4] is not None and km(META[s][2:4],M)<=110:
            c=cmp_(s)
            if c: A[s]=c
    print("stations compared",len(A))
    for s in sorted(S,key=lambda s:-A.get(s,{"w45":0})["w45"]):
        c=A.get(s); print(f"{s:6}{S[s]['short']:13}{META[s][4]:5}ft {km(META[s][2:4],M):4.0f}km",c and f"n {c['n']:3} speed r {c['r']:.2f} ratio {c['ratio']:.2f} dir off {c['dir']:+4.0f} within45 {c['w45']:.0%} faster than balloon {c['over']:.0%} vector match {c['vc']:.2f}")
    # my picks against all other stations in the same height and distance band
    print("\npicks vs others, by distance")
    for lo,hi in((0,30),(30,60),(60,110)):
        for nm,f in(("picks",lambda s:s in S),("others",lambda s:s not in S)):
            L=[A[s] for s in A if f(s) and lo<=km(META[s][2:4],M)<hi]
            if L: print(lo,hi,nm,len(L),{k:round(float(np.median([c[k] for c in L])),2) for k in("r","ratio","w45","over","vc")})
    json.dump({s:{k:float(v) for k,v in c.items()} for s,c in A.items()},open("balcmp.json","w"))
    # controls: what I threw out as sheltered / venturi
    print("\nthrown out"); 
    for s in("139SE","OTYC1","HRPSD","HF005","HP014","CWDSD","SOSSD","PAMSD","VHPSD","SYCSD","BMSSD","CTMSD","HP013","LXSC1","KRIV","HSGC1","HOSSD","CDVSD","PCKSD","KMYF"):
        if s in A: c=A[s]; print(f"{s:6}{(META[s][0] or '')[:22]:23}{META[s][4]:5} r {c['r']:.2f} ratio {c['ratio']:.2f} dir {c['dir']:+4.0f} w45 {c['w45']:.0%} over {c['over']:.0%} vc {c['vc']:.2f}")
