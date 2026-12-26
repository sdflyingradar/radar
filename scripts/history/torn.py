"""Wind at the top of lift against thermal strength (U/w*), replayed for every flown day: does wind strong against the lift cost height or climb? Dec 25 2026: no (137 flown days, r about 0; flown days only, so blown-out days are missing). Run torn.py 0 and torn.py 1, then torn2.py."""
import sys,json
sys.argv=[sys.argv[0]]+sys.argv[1:]; part=int(sys.argv[1])
sys.path.insert(0,"/home/claude/pg-wx-dashboard/scripts/history")
import replay; from datetime import date
src=open(replay.__file__).read().replace('"win", "launch_name")','"win", "launch_name","diag","hwind_avg")').replace("Path(__file__)",f"Path({replay.__file__!r})")
ns={"__name__":"x","__file__":replay.__file__}; exec(compile(src,"r","exec"),ns)
D=sorted({f["date"] for f in json.load(open("/home/claude/pg-wx-dashboard/data/flights_measured.json"))})[part::2]
out={}
for d in D:
    try: r=ns["score_day"](date.fromisoformat(d))
    except Exception as e: print(d,repr(e)[:100]); continue
    if r: out[d]=r["sites"]
json.dump(out,open(f"/home/claude/torn_{part}.json","w")); print(part,len(D),len(out))
