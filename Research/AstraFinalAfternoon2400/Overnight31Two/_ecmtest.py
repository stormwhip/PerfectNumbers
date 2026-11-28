import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126"),str(HERE)]
from PivotCheck import C
from FastForest import sigma_odd
import sympy, subprocess
p=subprocess.Popen(["wsl","-e","/mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/Overnight31Two/qbank","/home/storm/opn/"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=0)
def q(key):
    p.stdin.write((key+"\n").encode()); p.stdin.flush()
    line=p.stdout.readline().decode().strip()
    if line.endswith("MISS"): return []
    return [int(x) for x in line.split("=>",1)[1].split()]
for z,f in [(3152071073,18),(25951,60),(2238487,36),(341895312739,4),(72048099209171,4)]:
    S=sigma_odd(z,f)
    rem=S
    bank=q(f"{z} {f+1}")
    for x in bank:
        if rem%x==0:
            while rem%x==0: rem//=x
    print("z",z,"f",f,"Sdigits",len(str(S)),"bank",[len(str(x)) for x in bank],"remdigits",len(str(rem)),flush=True)
    if rem>1:
        t0=time.time()
        try:
            fac=sympy.factorint(rem, limit=10**6, use_rho=True, use_pm1=True, use_ecm=True) if rem.bit_length()<600 else None
        except Exception as e: fac=None
        print("   factorint bits",rem.bit_length(),"->",{str(k):v for k,v in (fac or {}).items()},"t",round(time.time()-t0,1),flush=True)
p.stdin.close()
