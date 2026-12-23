"""Venturi / channel test, measurements only. For each candidate against stations within 25 km:
ratio on/off (too high in one regime = accelerated), direction offset from the area's wind, and how much its direction is
locked to one line (axis) while the area's wind turns."""
from windpick import *
C="LJAC1 KNKX KMYF KSAN MSDSD HF004 BMRSD WRBSD ELFSD MADSD HF005 SQTSD LLDSD EUCSD SOSSD KRNM ROCSD HVYSD GOSC1 HOSSD HP014 RHSSD LHCSD VHPSD CDVSD 133SE GAVSD BUBSD SE084 ECSC1 126SE 318SE E4050 483SE HSGC1 139SE SE665 646SE SE149 465SE OMBSD CQ242 KSDM OTYC1 DHVSD MIGSD CWDSD LPTSD HAUSD CPOSD STTSD LFRSD HRPSD NDCSD LCMSD JULSD".split()
OK={s:o for s,o in OBS.items() if len(o)>700}
print("id name ft | ratio on, off, off/on | dir offset on, off | direction spread station/area | gust factor")
for s in C:
    if s not in OBS: print(s,"none"); continue
    N=[x for x in OK if x!=s and km(META[x][2:4],META[s][2:4])<=25]; o=OBS[s]; rows=[]
    for t in o:
        if not 10<=int(t[11:13])<=17 or o[t][1] is None: continue
        L=[OK[x][t] for x in N if t in OK[x] and OK[x][t][1] is not None]
        if len(L)<8: continue
        m=np.median([l[0] for l in L]); z=sum(min(l[0],15)*np.exp(1j*math.radians(l[1])) for l in L); co=abs(z)/sum(min(l[0],15) for l in L)
        if m<3.5 or co<.6: continue
        d=math.degrees(np.angle(z))%360; rows.append((o[t][0]/m,(o[t][1]-d+180)%360-180,20<=d<=140,d,o[t][1],o[t][3]/o[t][0] if o[t][3] and o[t][0]>5 else np.nan))
    r=np.array(rows,float)
    if len(r)<100: print(s,"few",len(r)); continue
    f=r[:,2]==1; on,of=r[~f],r[f]
    sd=lambda a:math.degrees(math.sqrt(-2*math.log(max(1e-6,abs(np.mean(np.exp(1j*np.radians(a))))))))
    a=np.median(on[:,0]);b=np.median(of[:,0]) if len(of)>20 else np.nan
    print(f"{s:6}{(META[s][0] or '')[:24]:25}{META[s][4]:5} | {a:.2f} {b:.2f} {b/a:.2f} | {np.median(on[:,1]):+4.0f} {np.median(of[:,1]) if len(of)>20 else np.nan:+4.0f} | {sd(on[:,4]):3.0f}/{sd(on[:,3]):3.0f} | {np.nanmedian(r[:,5]):.2f}")
