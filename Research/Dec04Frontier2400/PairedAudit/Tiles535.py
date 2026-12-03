"""Independent powered-residue audit for c7,c11; census/roughness/mass remain separate prerequisites."""
import sys,json,tempfile,subprocess
from pathlib import Path
from math import gcd,prod,isqrt
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from C7 import A,MOD,run
LIN=H.parents[1]/'ExactPricing2400/LinearPilot';sys.path.insert(0,str(LIN))
from Integer535 import plan,filters
C11=((538,121,89,331,397,463),(23,67,199,353,419,617),(661,683,727,859,881,947,991,1013,1123,1277))

def recheck(e,m):
    if m==538:
        # phi_269(31)/3229: 269 itself does NOT divide it; a divisor's all prime factors are 1 mod 538.
        assert A%269 and gcd(31-1,A)==1 and all(269%q for q in range(2,isqrt(269)+1))
        return [1]
    assert gcd(A,m)==1
    if m in (49,121):assert m==e**2
    else:assert m%e==1 and all(m%q for q in range(2,isqrt(m)+1))
    # y in exact orientation A=x^e*y. Enumerate multiplication with units, not a primitive-root filter.
    units=[r for r in range(1,m) if gcd(r,m)==1];pw={pow(r,e,m) for r in units}
    return [y for y in units if any(y*u%m==A%m for u in pw)]

def exactpow(z,e):
    lo=0;hi=1<<((z.bit_length()+e-1)//e)
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**e<=z:lo=mid
        else:hi=mid
    return hi**e==z or lo**e==z

def audit(scope=535):
    if scope==535:parts,gaps=plan();assert len(parts)==18 and len(gaps)==17
    else:
        from Integer534 import scope as plan534
        assert scope==534;parts,gaps=plan534();assert len(gaps)==15
    res=[]
    with tempfile.TemporaryDirectory(dir=H) as work:
        exe=str(Path(work)/'tiles.exe');subprocess.run(['g++','-O3','-std=c++17',str(H/'Join.cpp'),'-o',exe],check=True)
        for key,lo,hi in gaps:
            if key not in ((269,7,1),(269,11,1)):continue
            e=key[1];fs=tuple(tuple((m,recheck(e,m)) for m in seq) for seq in (MOD if e==7 else C11));assert fs==filters(e)
            width=80_000_000*prod(m for f in fs[:2] for m,v in f)//prod(len(v) for f in fs[:2] for m,v in f)
            tiles=[(lo+i*width,min(hi,lo+(i+1)*width-1)) for i in range((hi-lo)//width+1)];assert (scope!=535 or len(tiles)==6) and sum(h-l+1 for l,h in tiles)==hi-lo+1 and tiles[0][0]==lo and tiles[-1][1]==hi and all(x[1]+1==y[0] for x,y in zip(tiles,tiles[1:]))
            assert all(exactpow(x**e,e) and not exactpow(x**e+1,e) for x in (2,19,211))
            for l,h in tiles:
                count,ns,nx,ny=run(exe,l,h,fs);assert all(A%n or not exactpow(A//n,e) for n in ns);res.append(dict(power=e,lo=l,hi=h,pairs=count,emissions=ns));print(e,l,h,count,len(ns),flush=True)
    print(json.dumps(res),flush=True);return res
if __name__=='__main__':audit(int(sys.argv[1]) if sys.argv[1:] else 535)
