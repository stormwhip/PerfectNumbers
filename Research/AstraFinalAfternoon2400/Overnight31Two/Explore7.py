import sys, time
from pathlib import Path
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, sigma, valuation
from PivotCheck import C
import sympy
from sympy import factorint
from sympy.ntheory import primerange
# quick factor diagnostic for a few nodes of h=4
s=C.State([(31,2),(331,4)])
print("D",s.D)
for z in [37861,63601,3,5]:
    for f in [2,4,6,8]:
        S=sigma(z,f)
        t=time.time()
        # trial + factorint small
        fac=factorint(S, limit=10**6, use_rho=True, use_ecm=True) if S.bit_length()<140 else factorint(S, limit=10**6, use_rho=False, use_pm1=False, use_ecm=False)
        print(z,f,"digits",len(str(S)),"fac",{k:len(str(k)) for k in fac},"time",round(time.time()-t,2),flush=True)
