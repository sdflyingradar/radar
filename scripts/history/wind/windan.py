exec(open("/home/claude/windtest.py").read().split('if not os.path.exists')[0])
import warnings;warnings.filterwarnings("ignore")
ref,loc=pickle.load(open("/home/claude/ref.pkl","rb")); KT=1.15078
LAUNCH={"torrey":300,"lb":1050,"blossom":1500,"elsinore":2650,"soboba":2260,"otay":1550,"whalesv":1600,"lagunahorse@0":4540,"lagunahorse@1":5630}
def km(a,b): return math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*111.2*math.cos(math.radians(33)))
META={};OBS=collections.defaultdict(dict)
for f in sorted(glob.glob("/home/claude/wd/stations_*.json")): META.update(json.load(open(f)))
for f in sorted(glob.glob("/home/claude/wd/wind_*.csv.gz")):
    for r in csv.DictReader(gzip.open(f,"rt")):
        t=datetime.strptime(r["hour_utc"],"%Y-%m-%dT%H").replace(tzinfo=timezone.utc).astimezone(LA)
        if 9<=t.hour<=16: OBS[r["id"]][t.strftime("%Y-%m-%dT%H")]=(float(r["mph"]),float(r["dir"]) if r["dir"]!="" else None,float(r["vmph"]),float(r["gust"]) if r["gust"] else None)
def at(k,ft):
    v=ref.get(k)
    if v is None: return None
    p=v[3]; z=[q[0] for q in p]
    return np.interp(ft,z,[q[1] for q in p])*KT,np.interp(ft,z,[q[2] for q in p])*KT
def nxt(t): return (datetime.strptime(t,"%Y-%m-%dT%H")+timedelta(hours=1)).strftime("%Y-%m-%dT%H")
def test(sid,pt,ft):
    X=[];Y=[];S=[]
    for t,(s,d,vs,g) in OBS[sid].items():
        a=at((pt,t),ft);b=at((pt,nxt(t)),ft)
        if a is None or b is None: continue
        X.append(complex((a[0]+b[0])/2,(a[1]+b[1])/2)); S.append(s)
        Y.append(complex(-vs*math.sin(math.radians(d)),-vs*math.cos(math.radians(d))) if d is not None else 0j if s<1 else complex(np.nan,np.nan))
    X=np.array(X);Y=np.array(Y);S=np.array(S);k=~np.isnan(Y.real)
    if k.sum()<400: return None
    x,y,s=X[k],Y[k],S[k]; xs=abs(x)
    b=(np.vdot(x-x.mean(),y-y.mean()))/np.vdot(x-x.mean(),x-x.mean()); r=abs(np.vdot(x-x.mean(),y-y.mean()))/math.sqrt(np.vdot(x-x.mean(),x-x.mean()).real*np.vdot(y-y.mean(),y-y.mean()).real)
    w=xs>=10; m=w&(s>=3)
    dd=np.degrees(np.angle(y[m]/x[m])) if m.sum()>20 else np.array([np.nan])
    wrong=np.mean(abs(dd)>60) if m.sum()>20 else np.nan
    # speed: how well does the reading tell strong free wind (>=12) from light (<8)
    hi,lo=s[xs>=12],s[xs<8]
    auc=np.mean([(np.mean(lo<q)+.5*np.mean(lo==q)) for q in hi]) if len(hi)>25 and len(lo)>25 else np.nan
    return dict(id=sid,name=META[sid][0],net=META[sid][1],lat=META[sid][2],lon=META[sid][3],ft=META[sid][4],pt=pt,km=round(km(META[sid][2:4],loc[pt]),1),n=int(k.sum()),
      r=round(float(r),2),ratio=round(float(np.median(s[w]/xs[w])),2) if w.sum()>20 else None,calm=round(float(np.mean(s[w]<3)),2) if w.sum()>20 else None,
      turn=None if np.all(np.isnan(dd)) else round(float(np.nanmedian(dd))),off=round(float(wrong),2),auc=round(float(auc),2),med=round(float(np.median(s)),1),p90=round(float(np.percentile(s,90)),1),
      rs=round(float(np.corrcoef(xs,s)[0,1]),2))
if __name__=="__main__":
    out=[]
    for sid in OBS:
        la,lo=META[sid][2:4]; pt=min(loc,key=lambda p:km((la,lo),loc[p])); 
        if km((la,lo),loc[pt])>30: continue
        ft=max((META[sid][4] or 0)+400,600)
        q=test(sid,pt,ft)
        if q: out.append(q)
    print("stations",len(OBS),"tested",len(out)); json.dump(out,open("/home/claude/windscore.json","w"))
    A=lambda k:np.array([np.nan if q[k] is None else q[k] for q in out],float)
    for net in collections.Counter(q["net"] for q in out):
        i=[j for j,q in enumerate(out) if q["net"]==net]; print(net,len(i),"median r",np.nanmedian(A("r")[i]).round(2),"ratio",np.nanmedian(A("ratio")[i]).round(2),"off",np.nanmedian(A("off")[i]).round(2))
    print("r quantiles",np.nanpercentile(A("r"),[10,25,50,75,90]))
    for q in sorted(out,key=lambda q:-q["r"])[:40]: print(q["id"],q["name"][:24],q["net"][:6],q["ft"],q["pt"],q["km"],"r",q["r"],"ratio",q["ratio"],"calm",q["calm"],"turn",q["turn"],"off",q["off"],"auc",q["auc"],"p90",q["p90"])
