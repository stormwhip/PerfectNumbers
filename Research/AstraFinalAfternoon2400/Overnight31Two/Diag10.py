import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest, sigma_odd
import sympy
from math import isqrt
for h in [172,280,282,130,150,250]:
    fp=HERE/f"Work/best_{h}.json"
    if not fp.exists(): continue
    d=json.loads(fp.read_text())
    s=C.State([(31,2),(331,h)])
    owners=[tuple(x) for x in d["owners"]]
    ff=FastForest(s,d["roots"],owners,d["head"],record=True)
    v,mark=ff.lower()
    print("="*40,"h",h,"bound",len(str(v))-1)
    for (z,f,Cv) in list(ff.witness(mark)):
        if not Cv or Cv<=1: 
            print("  z",z,"f",f,"C small"); continue
        bits=Cv.bit_length()
        info=[]
        # small factors
        rem=Cv
        for p in list(sympy.primerange(2,10**6))[:8000]:
            if p*p>rem: break
            if rem%p==0:
                while rem%p==0: rem//=p
                info.append(int(p))
        # perfect power
        for e in (2,3,4):
            r=round(rem**(1/e)) if rem<10**500 else None
            if r:
                for cand in (r-1,r,r+1):
                    if cand>1 and cand**e==rem:
                        info.append(f"perfect{e}pow:{len(str(cand))}d")
        print("  z",z,"f",f,"Cbits",bits,"smallfac",info[:6],"rem prime",sympy.isprime(rem),"rem digits",len(str(rem)))
