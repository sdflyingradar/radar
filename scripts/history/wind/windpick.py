from windan import *
SN={"torrey":(20,(235,305)),"lb":(15,(200,320)),"blossom":(15,(200,315)),"elsinore":(14,(30,160)),"soboba":(15,(180,290)),"otay":(15,(200,320)),"whalesv":(15,(190,270)),"lagunahorse@0":(15,(180,300)),"lagunahorse@1":(15,(30,150))}
out=json.load(open("/home/claude/windscore.json")); G={q["id"]:q for q in out}
nanl=lambda x:-9 if x is None or x!=x else x
def good(q): return nanl(q["r"])>=.7 and nanl(q["ratio"])>=.55 and nanl(q["calm"])<=.1 and nanl(q["off"])<=.12 and nanl(q["auc"])>=.8 and q["n"]>=1300
V=[q for q in out if good(q)]
if __name__=="__main__":
    print("good",len(V),collections.Counter(q["net"] for q in V),"of tested",len(out))
    bad=lambda f:sum(f(q) for q in out)
    print("sheltered (ratio<.4)",bad(lambda q:q["ratio"] is not None and q["ratio"]<.4),"ratio .4-.55",bad(lambda q:q["ratio"] is not None and .4<=q["ratio"]<.55),"dead on windy days calm>.3",bad(lambda q:nanl(q["calm"])>.3),"vane off (off>.5)",bad(lambda q:nanl(q["off"])>.5),"r<.5",bad(lambda q:nanl(q["r"])<.5))
    L={q["id"]:0 for q in out}
    lap=json.load(open("/home/claude/pg-wx-dashboard/scripts/live/stations.json"))
    a=[G[s] for s in lap if s in G]; print("lapse stations tested",len(a),"good",sum(good(q) for q in a))
    for p,(lim,sec) in SN.items():
        C=[]
        for sid in OBS:
            if sid not in G or G[sid]["n"]<1300: continue
            d=km(META[sid][2:4],loc[p]) 
            if d>22: continue
            q=test(sid,p,LAUNCH[p]+150)
            if q and nanl(q["r"])>=.6 and nanl(q["ratio"])>=.4 and nanl(q["off"])<=.25: q["g"]=good(G[sid]); q["km"]=round(d,1); C.append(q)
        print("==",p,len(C))
        for q in sorted(C,key=lambda q:-(q["r"]+.5*nanl(q["auc"])-.006*q["km"]))[:9]: print("  ",q["id"],q["name"][:26],q["net"][:6],q["ft"],"ft",q["km"],"km r",q["r"],"ratio",q["ratio"],"off",q["off"],"auc",q["auc"],"GOOD" if q["g"] else "")
    json.dump([q["id"] for q in V],open("/home/claude/good.json","w"))
    keep=set(q["id"] for q in V)
    for p in SN:
        C=[]
        for sid in OBS:
            if sid in G and G[sid]["n"]>=1300 and km(META[sid][2:4],loc[p])<=22:
                q=test(sid,p,LAUNCH[p]+150)
                if q and nanl(q["r"])>=.7 and nanl(q["ratio"])>=.5 and nanl(q["off"])<=.12 and nanl(q["auc"])>=.85: C.append(sid)
        keep|=set(C)
    json.dump(sorted(keep),open("/home/claude/cand.json","w")); print("candidates",len(keep))
