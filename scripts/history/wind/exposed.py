"""Exposed stations from measurements only: windy against all neighbours in both regimes, low gust factor, agrees with neighbours."""
from windpick import *
live={l.split()[1] for l in open("live.txt") if l.split()[2]=="ok"}|set("HF004 HF005 HP014 PAMSD PAMC1 CLNSD F8651 E1401 E9957 COHSD VHPSD ELFSD PCKSD RHSSD CDVSD GAVSD JULSD HOSSD SSOSD CSPC1 BUBSD BMSSD CTMSD MGRSD BMRSD WRBSD".split())
A={"HF003":(32.7753,-116.4783)}
P={"torrey":loc["torrey"],"lb":loc["lb"],"blossom":loc["blossom"],"elsinore":loc["elsinore"],"soboba":loc["soboba"],"otay":loc["otay"],"whalesv":loc["whalesv"],"horse":loc["lagunahorse@0"],"laguna":loc["lagunahorse@1"],"palomar":(33.3352,-116.9542),"ramona":(33.07,-116.80),"fallbrook":(33.40,-117.25)}
OK={s:o for s,o in OBS.items() if len(o)>700}
OFFT=lambda t:None
for p,c in P.items():
    S=[s for s in OK if km(c,META[s][2:4])<=20]
    T=collections.Counter(t for s in S for t in OK[s]); T=[t for t,n in T.items() if n>=.5*len(S) and 10<=int(t[11:13])<=17]
    med={t:np.median([OK[s][t][0] for s in S if t in OK[s]]) for t in T}
    dirs={}
    for t in T:
        u=sum(min(OK[s][t][0],15)*np.exp(1j*math.radians(OK[s][t][1])) for s in S if t in OK[s] and OK[s][t][1] is not None); dirs[t]=math.degrees(np.angle(u))%360
    W=[t for t in T if med[t]>=np.percentile(list(med.values()),50)]
    R=[]
    for s in S:
        k=[t for t in W if t in OK[s]]
        if len(k)<150: continue
        on=[OK[s][t][0]/med[t] for t in k if not 20<=dirs[t]<=140]; of=[OK[s][t][0]/med[t] for t in k if 20<=dirs[t]<=140]
        g=[OK[s][t][3]/OK[s][t][0] for t in k if OK[s][t][3] and OK[s][t][0]>=5]
        kk=[t for t in T if t in OK[s]]; r=np.corrcoef([OK[s][t][0] for t in kk],[med[t] for t in kk])[0,1]
        R.append((np.median(on) if on else 0,np.median(of) if len(of)>15 else np.nan,np.median(g) if g else np.nan,r,s))
    key=lambda x:min(x[0],x[1] if x[1]==x[1] else x[0])+.5*x[0]
    R.sort(key=key,reverse=True); print("\n##",p,len(S),"stations; x-neighbour median onshore / offshore, gust factor, r")
    n=0
    for on,of,g,r,s in R:
        if s not in live and not s.startswith("HF"): continue
        n+=1
        if n>9 and not s.startswith("HF"): continue
        m=META[s]; print(f"  {s:6}{(m[0] or '')[:24]:25}{m[4]:5}ft {km(c,m[2:4]):5.1f}km  on {on:.2f} off {of:.2f} gf {g:.2f} r {r:.2f}{'' if s in live else ' (not live)'}")
