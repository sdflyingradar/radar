src=open("/home/claude/sw3.py").read().split('if __name__=="__main__":')[0]; exec(src)
import json
O={}
for d in days:
    H={h:vec(LB[:4],f"{d}T{h:02d}") for h in range(9,18)}
    if sum(H[h] is not None for h in H)<6: continue
    no=sum(bool(off(H[h])) for h in(9,10,11)); w=any(west(H[h]) for h in range(12,17))
    try: f=feats(d)
    except Exception: continue
    if f["s850"] is None: continue
    O[d]=dict(no=no,w=w,g=f["g"],s=f["s850"],dd=f["d850"],reg=f["reg"],regn=f["regn"],o15=f["sfc15"])
json.dump(O,open("/home/claude/swall.json","w")); print("days",len(O))
import json,collections
O=json.load(open("/home/claude/swall.json"))
def off(r): return r["dd"] is not None and (r["dd"]<=120)
def show(nm,S):
    n=len(S); o=sum(r["no"]>=2 for r in S); o1=sum(r["no"]>=1 for r in S); t=sum(r["no"]>=1 and r["w"] for r in S); st=sum(r["no"]>=2 and not r["w"] for r in S)
    print(f"{nm:44} days {n:3} | offshore morning at LB (>=1h) {o1:3} (>=2h) {o:3} | turned west {t:3} | stayed offshore {st:3} | west all along {sum(r['no']==0 and r['w'] for r in S)}")
V=list(O.values())
print(len(V),collections.Counter(r["reg"] for r in V))
show("tag Santa Ana",[r for r in V if r["reg"]=="Santa Ana"]); show("tag Switch day now",[r for r in V if r["reg"]=="Switch day"])
for lim in(6,8,10,12,14): show(f"Santa Ana, 850 <= {lim}",[r for r in V if r["reg"]=="Santa Ana" and r["s"]<=lim])
show("Santa Ana, 850 > 10",[r for r in V if r["reg"]=="Santa Ana" and r["s"]>10])
show("Santa Ana, 850<=10, g<=-2",[r for r in V if r["reg"]=="Santa Ana" and r["s"]<=10 and (r["g"] or 0)<=-2])
show("Santa Ana, 850<=10, g -2..-5, Oct-Apr",[r for d,r in O.items() if r["reg"]=="Santa Ana" and r["s"]<=10 and (r["g"] or 0)<=-2 and d[5:7] in("10","11","12","01","02","03","04")])
print("SA weak by month",collections.Counter(d[5:7] for d,r in O.items() if r["reg"]=="Santa Ana" and r["s"]<=10)); print("Switch by month",collections.Counter(d[5:7] for d,r in O.items() if r["reg"]=="Switch day"))
for d,r in O.items():
    if r["no"]>=1 and r["w"]: print(d,r["reg"],"850",round(r["s"]),round(r["dd"]),"g",r["g"] and round(r["g"],1),"hrs off",r["no"])
