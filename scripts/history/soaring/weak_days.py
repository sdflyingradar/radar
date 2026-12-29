import pickle,glob
from collections import defaultdict
from sob import *
o=pickle.load(open("sob.pkl","rb"))["soboba"]; D=sorted({a for a,_ in o}); S={}
for p in glob.glob("pg-wx-dashboard/history/scores/*.jsonl"):
    for l in open(p): r=json.loads(l); S[r["date"]]=r["sites"].get("soboba")
hit={d for d in D if late(datetime.fromisoformat(d),o,"soboba")}
A=defaultdict(lambda:[0]*6)
for d in D:
    s=S.get(d); 
    if not s or s.get("rating") is None: continue
    m=int(d[5:7]); r=s["rating"]; t=s.get("tags") or []; a=A[m]; a[0]+=1; h=d in hit
    a[1]+=h; a[2]+=h and r<2.5; a[3]+=h and r<3; a[4]+=h and "soaring" in t; a[5]+=r<2.5
print("month days | late soaring | of those rated <2.5, <3, already tagged soaring | all days <2.5")
for m in range(1,13): a=A[m]; print(m,a[0],a[1],a[2],a[3],a[4],a[5])
T=np.array(list(A.values())).sum(0); print("all",T,(T/T[0]).round(2)); w=np.array([A[m] for m in(11,12,1,2)]).sum(0); print("Nov-Feb",w,(w/w[0]).round(3)); u=np.array([A[m] for m in range(4,10)]).sum(0); print("Apr-Sep",u,(u/u[0]).round(3))
print("winter weak ones",[(d,round(S[d]["rating"],1),S[d]["tags"][:3]) for d in sorted(hit) if d[5:7] in("11","12","01","02") and S.get(d) and S[d]["rating"]<2.5][-10:])
