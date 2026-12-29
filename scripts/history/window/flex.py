"""Flexible flying window (2-6 h) against today's 3 h, replayed on 157 flight days and 179 random days (HRRR, 2021-2026). Dec 29, 2026.
Best 2 hours by lift (flyable ones first when nearly as good), then longer while the lift stays within half a point; one weaker hour allowed.
Result: the score hardly moves (random days 2.54 -> 2.56, flown days 3.51 -> 3.48; 4 % up and 1 % down by more than 0.3), and fits the flights
no better (rank correlation with height 0.47 -> 0.45, hours 0.50 -> 0.47). A few days flip hard (Soboba 1.4 -> 4.2 with a 2 h window; a flown Marshall
day 3.9 -> 1.0). It holds more of the airtime (47 -> 61 %), partly just because it is longer (4-5 h on average, a third at the 6 h limit).
Its length says nothing about the day: the same on red and green days, no relation to the hours flown.
Verdict: keep 3 h for the score; a flexible outline only makes sense as a display. Not built."""
import sys,json,math,time,random,os
ROOT="/home/claude/pg-wx-dashboard"; sys.path.insert(0,ROOT+"/scripts/history"); sys.path.insert(0,ROOT+"/scripts")
import replay; bf=replay.bf; from datetime import date
clamp=bf.clamp; FT=bf.FT; old_pick,old_late,old_ass=bf.pick_window,bf.late_window,bf.assess_day
BAD={"windy","otb","rain","aloft"}
def flex(site,hours,sunset_h,endgap):
    f0,f1=site.get("window") or [11,13]
    if site["kind"]=="ridge" or site.get("style")=="switch": return f0,f1
    by=dict(hours); bias=site.get("_bias_m",0.0); lo,hi=10,max(12,math.floor(sunset_h)-endgap)
    def m(s):
        t=[s["peak_top"]]+[u-bias for u,_ in (s.get("pts") or [])]; t=max(x for x in t if x is not None)*FT
        return bf.ceil_level(site,t)+.5*clamp(((s["wstar"] or 0)-.5)/2)
    M={h:m(by[h]) for h in range(lo,hi+1) if h in by}; ok={h:not(BAD&set(by[h]["codes"])) for h in M}
    pairs=[(h,h+1) for h in M if h+1 in M]
    if not pairs: return old_pick(site,hours,sunset_h)
    val=lambda p:(M[p[0]]+M[p[1]])/2-.03*abs(p[0]-f0)
    best=max(pairs,key=val); fl=[p for p in pairs if ok[p[0]] and ok[p[1]]]
    if fl:                                     # flyable hours first, when they are nearly as good
        b2=max(fl,key=val)
        if val(b2)>=val(best)-1.0: best=b2
    a,b=best; ref=(M[a]+M[b])/2; good=lambda h:h in M and M[h]>=ref-.5 and (ok[h] or not ok[a])
    while b-a+1<6:
        c=[]
        for h,far in ((a-1,a-2),(b+1,b+2)):
            if good(h): c.append((M[h],h,h))
            elif h in M and good(far) and b-a+1<=4 and M[h]>=ref-1.2: c.append((M[h]-1,h,far))   # one weaker hour doesn't end it
        if not c: break
        _,h,far=max(c); a,b=min(a,far),max(b,far)
    return a,b
def late(site,date_s,w0,w1,sunset_h):
    k=bf.LATE.get((site["id"],date_s),bf.LATE.get("all",0))
    if not k or site["kind"]=="ridge" or site.get("style")=="switch": return w0,w1
    end=math.floor(sunset_h)-1; a=w0+k
    return (a,min(max(w1,a+2),end)) if end-a>=1 else (w0,w1)
def setv(v):
    if v=="now": bf.pick_window,bf.late_window=old_pick,old_late
    else:
        gap={"flex3":3,"flex2":2}[v]; bf.pick_window=lambda s,h,x:flex(s,h,x,gap); bf.late_window=late
if __name__=="__main__":
    part=int(sys.argv[1]); src=open(replay.__file__).read(); F=sorted({f["date"] for f in json.load(open(ROOT+"/data/flights_measured.json"))})
    random.seed(4); allday=[f[:-8] for y in os.listdir("/home/claude/hist/hrrr") for f in os.listdir(f"/home/claude/hist/hrrr/{y}") if f.endswith(".json.gz")]
    R=random.sample(sorted(set(allday)-set(F)),180); D=sorted(set(F)|set(R)|{"2026-12-19"} & set(allday))[part::2]; out={}; t=time.time()
    for d in D:
        for v in("now","flex3","flex2"):
            setv(v)
            try: r=replay.score_day(date.fromisoformat(d))
            except Exception as e: print(d,v,repr(e)[:120],flush=True); r=None
            if r: out.setdefault(d,{})[v]=r["sites"]
        if len(out)%20==1: print(part,len(out),len(D),round(time.time()-t),flush=True); json.dump(out,open(f"/home/claude/flex_{part}.json","w"))
    json.dump(out,open(f"/home/claude/flex_{part}.json","w")); print("done",part,len(out),round(time.time()-t))
