import json,numpy as np
S={**json.load(open("/home/claude/torn_0.json")),**json.load(open("/home/claude/torn_1.json"))}
F=[f for f in json.load(open("/home/claude/pg-wx-dashboard/data/flights_measured.json")) if f["site"]!="torrey"]
B={}
for f in F:
    k=(f["date"],f["site"])
    if k not in B or f["near_max_ft"]>B[k]["near_max_ft"]: B[k]=f
R=[]
for (dt,s),f in B.items():
    q=(S.get(dt) or {}).get(s)
    if not q or not q.get("diag"): continue
    g=q["diag"].get("HRRR"); 
    if not g or not g.get("w") or not g.get("aloft") or not g.get("top"): continue
    U=g["aloft"][1]*.44704; R.append((U/g["w"],g["w"],g["aloft"][1],g["top"]-f["launch_ft"],f["near_max_ft"]-g["top"],f["climb_med"] or np.nan,f["hours"],f["near_max_ft"]-f["launch_ft"],s,dt,q["rating"],f.get("n_thermals") or 0))
R.sort(key=lambda r:r[0]); print("pairs",len(R))
def show(nm,X):
    print("\n"+nm,len(X))
    if len(X)<12: return
    n=len(X)//3
    for a,b in ((0,n),(n,2*n),(2*n,len(X))):
        q=X[a:b]; m=lambda i:np.nanmedian([r[i] for r in q]); print(f"  U/w* {q[0][0]:.1f}-{q[-1][0]:.1f}: w* {m(1):.1f} aloft {m(2):.0f} | flown-radar top {m(4):+.0f} ft | climb {m(5):.2f} | {m(6):.1f} h | over launch {m(7):.0f} | rating {m(10):.1f}")
    v=np.array([[r[0],r[1],r[2],r[4],r[5],r[6],r[7],r[10]] for r in X],float); v=v[np.isfinite(v).all(1)]; c=np.corrcoef(v.T); print("  r with [top err, climb, hours, gain, rating]: U/w*",c[0,3:].round(2)," w*",c[1,3:].round(2)," wind",c[2,3:].round(2))
show("all",R); show("lb",[r for r in R if r[8]=="lb"]); show("lb+blossom+marshall Nov-Feb",[r for r in R if r[9][5:7] in("11","12","01","02")]); show("shallow, top<2000 over launch",[r for r in R if r[3]<2000])
print("\nstrong ratio and shallow:"); [print(r[9],r[8],f"ratio {r[0]:.1f} w* {r[1]} aloft {r[2]} top+{r[3]:.0f} flown+{r[7]:.0f} climb {r[5]} {r[6]}h rating {r[10]}") for r in R if r[0]>=2.2 and r[3]<2000]
