import re
from windpick import *
IE=[s for s in OBS if len(OBS[s])>500 and 33.50<=META[s][2]<=34.02 and -117.50<=META[s][3]<=-116.75]
WS=[s for s in OBS if len(OBS[s])>300 and km((33.284,-116.667),META[s][2:4])<=20]
src=open("/home/claude/venturi.py").read().replace("from windpick import *","")
import io,contextlib
for nm,C0 in(("IE",IE),("WARNER",WS)):
    BUF=io.StringIO()
    with contextlib.redirect_stdout(BUF): exec(re.sub(r'^C=".*"\.split\(\)',"C=C0",src,flags=re.M),{**globals()})
    rows=[]
    for l in BUF.getvalue().split("\n")[1:]:
        m=re.match(r"(\S+)\s+(.*?)\s+(\d+) \|\s*([\d.]+|nan)\s+([\d.]+|nan)\s+([\d.]+|nan) \|\s*(\S+)\s+(\S+) \|\s*(\d+)/\s*(\d+) \| (\S+)",l)
        if m:
            on,of,q=[float(m[i]) for i in(4,5,6)]; do,df=[abs(float(m[i])) for i in(7,8)]
            ok=on>=1.2 and (of!=of or of>=1.15) and (q!=q or .65<=q<=1.5) and do<=25 and (df!=df or df<=25) and float(m[11])<=1.92
            rows.append((ok,on,l,m[1]))
    print("\n##",nm,len(rows))
    for ok,on,l,s in sorted(rows,key=lambda r:(-r[0],-r[1])):
        if ok or nm=="WARNER": print("PASS" if ok else "    ",l,"|",round(META[s][2],3),round(META[s][3],3),"n",len(OBS[s]),META[s][1])
