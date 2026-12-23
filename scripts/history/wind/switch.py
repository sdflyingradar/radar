from windpick import *
LB=["HF004","BMRSD","WRBSD","RPQSD","ELFSD"]; CO=["LJAC1","KNKX","ELFSD","CBDSD","BUBSD"]
days=sorted({t[:10] for t in OBS["BMRSD"]}); print(days[0],days[-1],len(days))
def vec(ids,k):
    L=[OBS[s][k] for s in ids if k in OBS.get(s,{}) and OBS[s][k][1] is not None and OBS[s][k][0] is not None]
    if len(L)<2: return None
    u=np.mean([a[0]*math.sin(math.radians(a[1])) for a in L]);v=np.mean([a[0]*math.cos(math.radians(a[1])) for a in L])
    return math.hypot(u,v),math.degrees(math.atan2(u,v))%360,np.mean([a[0] for a in L])
off=lambda r:r and 10<=r[1]<=150 and r[0]>=3
west=lambda r:r and 200<=r[1]<=330 and r[0]>=3
rows=[]
for d in days:
    H={h:vec(LB[:4],f"{d}T{h:02d}") for h in range(9,18)}; C={h:vec(CO,f"{d}T{h:02d}") for h in range(9,18)}
    if sum(bool(off(H[h])) for h in(9,10,11))<2: continue
    sw=next((h for h in range(11,17) if west(H[h]) and (west(H[h+1]) if H.get(h+1) else True)),None)
    rows.append((d,sw,H,C))
print("offshore mornings",len(rows),"switched to west by 4 pm",sum(r[1] is not None for r in rows),"hours",collections.Counter(r[1] for r in rows))
def ev(nm,f):
    n=hit=0;lead=[];miss=0
    for d,sw,H,C in rows:
        h=next((h for h in range(10,16) if H[h] and C[h] and not west(H[h]) and f(H,C,h)),None)
        if h is None: miss+=sw is not None; continue
        n+=1
        if sw is not None and sw>h: hit+=1; lead.append(sw-h)
    print(f"{nm:44} fired {n:3} switched after {hit:3} = {hit/max(1,n):.0%}  switches missed {miss}  lead h median {np.median(lead) if lead else None}, within 2 h {sum(l<=2 for l in lead)}")
ev("LB calm (<4)",lambda H,C,h:H[h][0]<4)
ev("coast west",lambda H,C,h:west(C[h]))
ev("LB calm + coast west",lambda H,C,h:H[h][0]<4 and west(C[h]))
ev("LB calm <3 + coast west",lambda H,C,h:H[h][0]<3 and west(C[h]))
ev("LB <5 & dropping + coast west",lambda H,C,h:H[h][0]<5 and west(C[h]) and H.get(h-1) and H[h][0]<H[h-1][0])
ev("no signal needed: LB still off, h>=10",lambda H,C,h:True)
for d in [r for r in rows][-12:]: print(d[0],"switch",d[1],{h:(round(v[0]),round(v[1])) for h,v in d[2].items() if v},"coast",{h:(round(v[0]),round(v[1])) for h,v in d[3].items() if v})
