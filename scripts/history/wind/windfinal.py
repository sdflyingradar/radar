from windpick import *
out=json.load(open("/home/claude/windscore.json")); G={q["id"]:q for q in out}
live={}
for l in open("/home/claude/live.txt"):
    a=l.split()
    if a[2]=="ok": live[a[1]]=(int(a[3]),int(a[4]),int(a[6]))
import statistics as st
for pre in("SDG&E","SCE","RAWS","ASOS","APRS"):
    f={"SDG&E":lambda s:s.endswith("SD") and s[0]!="K","SCE":lambda s:"SE" in s and not s.endswith("SD"),"RAWS":lambda s:META[s][1]=="RAWS","ASOS":lambda s:META[s][1]=="ASOS","APRS":lambda s:META[s][1]=="APRSWXNET"}[pre]
    a=[live[s] for s in live if f(s)]; 
    if a: print(pre,len(a),"age median",st.median(x[0] for x in a),"max",max(x[0] for x in a),"every",st.median(x[1] for x in a),"with gusts",sum(x[2]>0 for x in a))
# per launch, best live stations; and by how much the reading should be scaled to the free wind at launch height
sel=collections.OrderedDict()
for p,(lim,sec) in SN.items():
    C=[]
    for s in live:
        if s not in G or live[s][0]>150: continue
        d=km(META[s][2:4],loc[p])
        if d>(16 if p not in("whalesv","otay") else 19): continue
        q=test(s,p,LAUNCH[p]+150)
        if not q or nanl(q["r"])<.68 or nanl(q["ratio"])<.5 or nanl(q["off"])>.15 or nanl(q["auc"])<.84: continue
        q["km"]=round(d,1); q["s"]=q["r"]+.5*q["auc"]-.012*d-.15*max(0,.75-q["ratio"]); C.append(q)
    C.sort(key=lambda q:-q["s"]); K=[]
    for q in C:
        if all(km((q["lat"],q["lon"]),(k["lat"],k["lon"]))>2.5 for k in K): K.append(q)
        if len(K)==4: break
    print("==",p,len(C))
    for q in K:
        # what free wind goes with a reading of 10+
        F=[];Rd=[]
        for t,(s,d,vs,g) in OBS[q["id"]].items():
            a=at((p,t),LAUNCH[p]+150)
            if a: F.append(math.hypot(*a)); Rd.append(s)
        F=np.array(F);Rd=np.array(Rd); m=Rd>=10; days=np.array([t[:7] for t in OBS[q["id"]] if at((p,t),LAUNCH[p]+150)])
        h1=np.corrcoef(F[days<="2026-06"],Rd[days<="2026-06"])[0,1];h2=np.corrcoef(F[days>"2026-06"],Rd[days>"2026-06"])[0,1]
        print("  ",q["id"],q["name"][:24],q["ft"],"ft",q["km"],"km r",q["r"],"ratio",q["ratio"],"auc",q["auc"],"| reads 10+:",round(100*m.mean()),"% of hours; free wind then 12+:",round(100*np.mean(F[m]>=12)) if m.any() else None,"% ; when <10, 12+ :",round(100*np.mean(F[~m]>=12)),"% | halves",round(h1,2),round(h2,2),"| age",live[q["id"]][0])
        sel.setdefault(q["id"],[]).append(p)
print(len(sel)); json.dump(sel,open("/home/claude/sel.json","w"))
