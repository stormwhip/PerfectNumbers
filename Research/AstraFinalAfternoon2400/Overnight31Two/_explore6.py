import sys, time
from pathlib import Path
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import state, B, valuation
from PivotCheck import C
import sympy
from sympy.ntheory import factorint
res=[4,6,130,150,172,178,192,222,240,250,280,282]
for h in res:
    row=((31,2),(331,h)); s=C.State(list(row))
    D=s.D
    fac=factorint(D, limit=10**6, use_rho=False, use_pm1=False, use_ecm=False)
    roots=sorted(fac)
    K=[q for q in roots if q<2**64]
    print("h",h,"D digits",len(str(D)),"smallfac",{k:v for k,v in fac.items() if k<2**64}, "rem digits",[len(str(k)) for k in fac if k>=2**64], flush=True)
    F=C.Forest(s,K,{},1); b,_=F.lower()
    print("   roots",K,"head1 digits",len(str(b))-1,flush=True)
    F2=C.Forest(s,K,{},1024); b2,_=F2.lower()
    print("   head1024 digits",len(str(b2))-1,flush=True)
