"""Station tables for wind.html, second version: the club's launch sensors are the yardstick where they exist
(Little Black, Horse), HRRR at launch height elsewhere; separate tables for onshore and offshore (20-140 deg) hours."""
exec(open("/home/claude/spread.py").read().split("north=")[0])
old=json.load(open("/home/claude/pg-wx-dashboard/data/wind_stations.json"))
V={p:[s for s in sel if p in sel[s]] for p in SN}
V["lb"]=["BMRSD","WRBSD","RPQSD","ELFSD"]; V["lagunahorse@0"]=["BMSSD","CTMSD","LPTSD"]
FILL={"COHSD":"lb","CDVSD":"lb","PCKSD":"lb","SSOSD":"blossom","HOSSD":"lagunahorse@1","BUBSD":"elsinore","CSPC1":"elsinore"}
OWN={"HF004":("Little Black launch","lb"),"HF005":("El Cap launch","blossom"),"HP014":("Boucher Hill",None)}
QQ=[0,10,25,40,50,60,70,80,87,92,95,97.5,99]
week=lambda t:date.fromisoformat(t[:10]).toordinal()//7
def tab(s,p,K,want):
    k=[t for t in K if t in OBS[s] and off(TT[p][t][1])==want]
    if len(k)<60: return None
    return np.percentile([OBS[s][t][0] for t in k],QQ),np.percentile([TT[p][t][0] for t in k],QQ)
def conv(x,ab): a,b=ab; a=a+np.arange(len(a))*1e-6; return float(np.interp(x,a,b)) if x<=a[-1] else b[-1]*x/a[-1]
def vec(L):
    u=sum(min(s,15)*math.sin(math.radians(d)) for s,d in L);v=sum(min(s,15)*math.cos(math.radians(d)) for s,d in L); return math.degrees(math.atan2(u,v))%360 if L else None
def est(p,ids,TB,t):
    o={s:OBS[s][t] for s in ids if t in OBS[s]}
    if len(o)<2: return None
    d=vec([(x[0],x[1]) for x in o.values() if x[1] is not None]); z=d is not None and off(d)
    e=[conv(o[s][0],TB[s][z] or TB[s][not z]) for s in o if s in TB and (TB[s][0] or TB[s][1])]
    return (np.median(e),d,np.ptp(e),np.ptp([x[0] for x in o.values()])) if len(e)>=2 else None
if __name__=="__main__":
    print("held-out weeks")
    for p in SN:
        for nm,ids in (("old",[s for s in sel if p in sel[s]]),("new",V[p])):
            r=[]
            for h in(0,1):
                tr=[t for t in TT[p] if week(t)%2==h];TB={s:(tab(s,p,tr,False),tab(s,p,tr,True)) for s in ids}
                if nm=="old":
                    TB={s:(old["stations"][s]["q"][p],)*2 for s in ids}; TB={s:tuple((np.array(x[0]),np.array(x[1])) for x in v) for s,v in TB.items()}
                for t in TT[p]:
                    if week(t)%2!=h:
                        e=est(p,ids,TB,t)
                        if e: r.append((e[0],TT[p][t][0],e[2],e[3],off(TT[p][t][1]),abs((e[1]-TT[p][t][1]+180)%360-180)))
            r=np.array(r,float);o=r[:,4]==1;w=r[:,1]>=12
            f=lambda q:(round(abs(q[:,0]-q[:,1]).mean(),1),"spread",round(np.median(q[:,2]),1),"raw spread",round(np.median(q[:,3]),1))
            print(p,nm,len(ids),"ON",*f(r[~o]),"| OFF",*f(r[o]),"| windy 12+ caught at est>=10.5",round(100*np.mean(r[w,0]>=10.5)),"%  false",round(100*np.mean(r[r[:,0]>=10.5,1]<9)),"%")
    FULL={p:{s:(tab(s,p,TT[p],False),tab(s,p,TT[p],True)) for s in V[p]} for p in SN}
    # circling wind, his 2026 flights
    src=open("/home/claude/driftall.py").read().split("from windpick import *")[0]; exec(src)
    H=collections.defaultdict(list)
    for s,t,u,v,z in DR: H[(s,t)].append((u,v))
    R=[]
    for (s,t),L in sorted(H.items()):
        p={"horse":"lagunahorse@0","laguna":"lagunahorse@1"}.get(s,s)
        if len(L)<4 or p not in V: continue
        e=est(p,V[p],FULL[p],t)
        if e:
            u,v=np.median([x[0] for x in L]),np.median([x[1] for x in L]);w=math.hypot(u,v);d=math.degrees(math.atan2(-u,-v))%360
            c=OBS[CL[p]].get(t) if p in CL else None; R.append((p,t,round(w,1),round(d),round(e[0],1),round(e[1]),c and c[0])); print(*R[-1])
    for nm,f in(("lb",lambda p:p=="lb"),("others",lambda p:p!="lb")):
        a=np.array([(r[2],r[4]) for r in R if f(r[0])]);print(nm,"stations vs circling: hours",len(a),"MAE",round(abs(a[:,0]-a[:,1]).mean(),1),"bias",round((a[:,1]-a[:,0]).mean(),1))
    # file
    L=lambda ab:None if ab is None else [[round(float(x),1) for x in ab[0]],[round(float(x),1) for x in ab[1]]]
    J={"made":"2026-12-23","about":"Per launch, station reading (mph) -> wind at launch (mph): on = onshore hours, off = offshore hours (20-140 deg). Yardstick: club launch sensor at Little Black and Horse, HRRR at launch height elsewhere.","launches":old["launches"],"stations":{}}
    nm=lambda m:(m[0].replace("SCE ","").title() if m[0].isupper() else m[0].replace("SCE ",""))
    for p in SN:
        for s in V[p]:
            m=META[s];e=J["stations"].setdefault(s,{"name":nm(m),"lat":m[2],"lon":m[3],"ft":m[4],"q":{}}); a,b=FULL[p][s]; e["q"][p]={"on":L(a),"off":L(b)}
    for s,p in FILL.items():
        m=META[s]; J["stations"][s]={"name":nm(m),"lat":m[2],"lon":m[3],"ft":m[4],"fill":1,"q":{p:{"on":L(tab(s,p,TT[p],False)),"off":L(tab(s,p,TT[p],True))}}}
    for s,(n,p) in OWN.items():
        m=META[s]; J["stations"][s]={"name":n,"lat":m[2],"lon":m[3],"ft":m[4],"own":p or 1,"q":{}}
    json.dump(J,open("/home/claude/ws2.json","w"),separators=(",",":")); print(len(J["stations"]),"stations",{s:e["name"] for s,e in J["stations"].items()})
