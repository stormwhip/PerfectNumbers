import sys, subprocess
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, valuation
from PivotCheck import C
import sympy
keys={int(x) for x in (HERE/"ecpp_keys.txt").read_text().split()}
p=subprocess.Popen(["wsl","-e","/mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/Overnight31Two/qbank","/home/storm/opn/"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=0)
def q(key):
    p.stdin.write((key+"\n").encode()); p.stdin.flush()
    line=p.stdout.readline().decode().strip()
    if line.endswith("MISS"): return None
    return [int(x) for x in line.split("=>",1)[1].split()]
def factor_sigma(z,f):
    """Return (all certifiable factors, residual composite) using bank + own factoring."""
    S=(z**(f+1)-1)//(z-1)
    bank=q(f"{z} {f+1}")
    rem=S
    facs=[]
    if bank:
        for x in bank:
            if x>1 and rem%x==0:
                cnt=0
                while rem%x==0: rem//=x; cnt+=1
                facs.append((x,cnt))
    if rem>1 and rem.bit_length()<=130:
        try: f2=sympy.factorint(rem)
        except Exception: f2=None
        if f2 and sympy.prod(k**e for k,e in f2.items())==rem:
            facs.extend(f2.items()); rem=1
    return facs,rem,S
z=3; f=2
# follow biggest certifiable factor chain for binding candidate f
chain=[(3,1)]
seen={3}
for depth in range(20):
    facs,rem,S=factor_sigma(z,f)
    cands=[(x,c) for x,c in facs if x not in seen and x not in (7,11,19) and (x<2**64 and sympy.isprime(x) or x in keys)]
    cands.sort(reverse=True)
    print(depth,"z",z,"f",f,"Sdigits",len(str(S)),"remdigits",len(str(rem)),"nfactors",len(facs),"cert cands",[(str(x),len(str(x)),c) for x,c in cands[:4]])
    if not cands: print("STOP no certifiable factor"); break
    x,c=cands[0]
    seen.add(x)
    z=x; f=c+(c%2)
    chain.append((z,f))
    if depth>15: break
print("chain",chain)
p.stdin.close()
