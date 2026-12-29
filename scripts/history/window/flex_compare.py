import json,numpy as np
from collections import Counter,defaultdict
R={**json.load(open("flex_0.json")),**json.load(open("flex_1.json"))}
F=[f for f in json.load(open("pg-wx-dashboard/data/flights_measured.json"))]
B={}
for f in F:
    k=(f["date"],f["site"])
    if k not in B or f["near_max_ft"]>B[k]["near_max_ft"]: B[k]=f
TH=["lb","blossom","soboba","otay","whalesv","marshall","santabarbara","owens","lagunahorse"]
fl={d for d,_ in B}; hr=lambda t:int(t[:2])+int(t[3:5])/60
print("days",len(R),"flight days",len(fl&set(R)))
for v in("flex3","flex2"):
    print("\n==",v)
    for nm,sel in (("random days",[d for d in R if d not in fl]),("flight days at the flown site",None)):
        P=[(d,s) for d in sel for s in TH] if sel is not None else [(d,s) for d,s in B if s in TH and d in R]
        a=[];L=Counter();X=[]
        for d,s in P:
            n,m=R[d]["now"].get(s),R[d][v].get(s)
            if not n or not m or n["rating"] is None or m["rating"] is None: continue
            a.append((n["rating"],m["rating"])); w=m["win"]; L[w[1]-w[0]+1]+=1; X.append((m["rating"]-n["rating"],d,s,n["rating"],m["rating"],n["win"],w,m["top_ft"]-n["top_ft"] if m["top_ft"] and n["top_ft"] else 0))
        A=np.array(a); D=A[:,1]-A[:,0]; print(nm,len(A),f"mean now {A[:,0].mean():.2f} new {A[:,1].mean():.2f} | up>.3 {np.mean(D>.3):.0%} down>.3 {np.mean(D<-.3):.0%} | >=2.5 now {np.mean(A[:,0]>=2.5):.0%} new {np.mean(A[:,1]>=2.5):.0%} | red->fly {np.sum((A[:,0]<1.6)&(A[:,1]>=2.5))} fly->red {np.sum((A[:,0]>=2.5)&(A[:,1]<1.6))}"); print("   length",{k:f"{L[k]/len(A):.0%}" for k in sorted(L)},"top change median",np.median([x[7] for x in X]))
        X.sort(); print("   most down",[(x[1],x[2],round(x[3],1),round(x[4],1),x[5],x[6]) for x in X[:5]]); print("   most up",[(x[1],x[2],round(x[3],1),round(x[4],1),x[5],x[6]) for x in X[-6:]])
    # window against the hours flown; rating against the flight
    q=[];r=[]
    for (d,s),f in B.items():
        if s not in TH or d not in R: continue
        n,m=R[d]["now"].get(s),R[d][v].get(s)
        if not n or not m or not f.get("takeoff_local"): continue
        t0=hr(f["takeoff_local"]); t1=t0+f["hours"]; ov=lambda w:max(0,min(t1,w[1]+1)-max(t0,w[0]))/max(.1,t1-t0); inn=lambda w:w[0]<=t0<w[1]+1
        q.append((ov(n["win"]),ov(m["win"]),inn(n["win"]),inn(m["win"]),n["win"][1]-n["win"][0]+1,m["win"][1]-m["win"][0]+1,f["hours"])); r.append((n["rating"],m["rating"],f["near_max_ft"]-f["launch_ft"],f["hours"],f["max_dist_km"]))
    q=np.array(q,float); r=np.array(r,float); rk=lambda x:np.argsort(np.argsort(x)); print(" flights",len(q),f"airtime inside window now {q[:,0].mean():.0%} new {q[:,1].mean():.0%} | takeoff inside now {q[:,2].mean():.0%} new {q[:,3].mean():.0%}"); print("  rank corr with height, hours, distance: now",[round(np.corrcoef(rk(r[:,0]),rk(r[:,j]))[0,1],2) for j in(2,3,4)],"new",[round(np.corrcoef(rk(r[:,1]),rk(r[:,j]))[0,1],2) for j in(2,3,4)],"| window length vs hours flown",round(np.corrcoef(q[:,5],q[:,6])[0,1],2))
    mo=defaultdict(list)
    for d in R:
        for s in("lb","blossom"):
            m=R[d][v].get(s)
            if m and m["win"]: mo["DJF" if d[5:7] in("12","01","02") else "MAM" if d[5:7] in("03","04","05") else "JJA" if d[5:7] in("06","07","08") else "SON"].append(m["win"])
    print("  LB+Blossom",{k:(f"len {np.mean([b-a+1 for a,b in x]):.1f}",f"start {np.mean([a for a,_ in x]):.1f}",f"end {np.mean([b+1 for _,b in x]):.1f}") for k,x in mo.items()})
    # does length say anything beyond the score
print("\nflight hours by takeoff in flight log:",Counter(int(f["takeoff_local"][:2]) for f in F if f["site"] in TH))
# length of window by rating
for v in("flex2",):
    x=[(R[d][v][s]["rating"],R[d][v][s]["win"][1]-R[d][v][s]["win"][0]+1) for d in R for s in TH if R[d][v].get(s) and R[d][v][s]["win"]]; x=np.array(x); print("length by rating",[(a,b,round(x[(x[:,0]>=a)&(x[:,0]<b)][:,1].mean(),1)) for a,b in((1,1.6),(1.6,2.5),(2.5,3.5),(3.5,5.1))])
