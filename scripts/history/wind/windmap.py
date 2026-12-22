from windpick import *
sel=json.load(open("/home/claude/sel.json"))
week=lambda t:date.fromisoformat(t[:10]).toordinal()//7
Q=np.linspace(0,100,41)
S={};F={}
for p in SN:
    F[p]={t:at((p,t),LAUNCH[p]+150) for (pp,t) in ref if pp==p and 9<=int(t[11:13])<=16}
def qm(x,a,b): return np.interp(x,a,b)
def est(p,ids,tab,t):
    e=[];u=0j
    for s in ids:
        o=OBS[s].get(t)
        if not o or s not in tab: continue
        e.append(qm(o[0],*tab[s])); 
        if o[1] is not None: u+=min(o[2],15)*complex(-math.sin(math.radians(o[1])),-math.cos(math.radians(o[1])))
    return (np.median(e),u) if len(e)>=2 else None
print("held-out weeks: site estimate from its stations vs model free wind at launch height")
for p in SN:
    ids=[s for s in sel if p in sel[s]]; T=[t for t in F[p] if F[p][t]]
    E=[];R=[];raw=[];D=[]
    for half in(0,1):
        tr=[t for t in T if week(t)%2==half]; te=[t for t in T if week(t)%2!=half]
        tab={}
        for s in ids:
            k=[t for t in tr if t in OBS[s]]; 
            if len(k)<300: continue
            a=np.percentile([OBS[s][t][0] for t in k],Q)+np.arange(41)*1e-6; b=np.percentile([math.hypot(*F[p][t]) for t in k],Q); tab[s]=(a,b)
        for t in te:
            e=est(p,ids,tab,t)
            if not e: continue
            f=complex(*F[p][t]); E.append(e[0]);R.append(abs(f)); raw.append(np.median([OBS[s][t][0] for s in ids if t in OBS[s]]))
            if abs(f)>=6 and abs(e[1])>5: D.append(abs(math.degrees(np.angle(e[1]/f))))
    E=np.array(E);R=np.array(R);raw=np.array(raw); w=R>=13; 
    print(p,len(ids),"n",len(E),"MAE",round(abs(E-R).mean(),1),"corr",round(np.corrcoef(E,R)[0,1],2),"| free 13+:",round(100*w.mean()),"% hours; est 12+ catches",round(100*np.mean(E[w]>=12)),"% ; raw 10+ catches",round(100*np.mean(raw[w]>=10)),"% ; est>=12 -> free>=10 in",round(100*np.mean(R[E>=12]>=10)),"% ; raw>=10 -> free>=10 in",round(100*np.mean(R[raw>=10]>=10)) if (raw>=10).any() else None,"% ; direction within 45:",round(100*np.mean(np.array(D)<=45)),"%")
# your flights
L=[r for r in json.load(open("/home/claude/pg-wx-dashboard/data/learn.json"))["days"] if r["date"]>="2026"]
print("2026 flown site-days",collections.Counter(r["site"] for r in L))
for r in L:
    p={"lagunahorse":"lagunahorse@1" if "aguna" in str(r.get("launch")) else "lagunahorse@0"}.get(r["site"],r["site"])
    if p not in SN: continue
    ids=[s for s in sel if p in sel[s]]; k=r["takeoffs"][0][:2]; t=f"{r['date']}T{k}"
    print(r["date"],p,r["takeoffs"][0],{s:(OBS[s][t][0],OBS[s][t][1],OBS[s][t][3]) for s in ids if t in OBS[s]},"model",None if not F[p].get(t) else (round(math.hypot(*F[p][t])),round((math.degrees(math.atan2(-F[p][t][0],-F[p][t][1])))%360)))
tabs={"made":"2026-12-22","about":"Stations that follow the free wind, chosen from 698 tested on 2026 flying hours; per launch, q pairs: station reading (mph) -> free wind at launch height (mph)","launches":{},"stations":{}}
NM={"torrey":"Torrey","lb":"Little Black","blossom":"Blossom","elsinore":"Elsinore","soboba":"Soboba","otay":"Otay","whalesv":"Whale's V","lagunahorse@0":"Horse","lagunahorse@1":"Laguna"}
QQ=[0,10,25,40,50,60,70,80,87,92,95,97.5,99]
for p in SN: tabs["launches"][p]={"name":NM[p],"lat":loc[p][0],"lon":loc[p][1],"ft":LAUNCH[p],"dir":list(SN[p][1])}
for s in sel:
    m=META[s]; e={"name":m[0].replace("SCE ","").title() if m[0].isupper() else m[0].replace("SCE ",""),"lat":m[2],"lon":m[3],"ft":m[4],"q":{}}
    for p in sel[s]:
        k=[t for t in F[p] if F[p][t] and t in OBS[s]]
        a=np.percentile([OBS[s][t][0] for t in k],QQ);b=np.percentile([math.hypot(*F[p][t]) for t in k],QQ)
        e["q"][p]=[[round(float(x),1) for x in a],[round(float(x),1) for x in b]]
    tabs["stations"][s]=e
    p=sel[s][0]; a,b=e["q"][p]; k=[OBS[s][t][0] for t in OBS[s]]
    print(s,e["name"],p,"reads",[round(float(np.interp(x,b,a)),1) for x in(9,12)],"for free wind 9/12; hours over",round(100*np.mean(np.array(k)>=np.interp(9,b,a))),round(100*np.mean(np.array(k)>=np.interp(12,b,a))))
json.dump(tabs,open("/home/claude/pg-wx-dashboard/data/wind_stations.json","w"),separators=(",",":"))
