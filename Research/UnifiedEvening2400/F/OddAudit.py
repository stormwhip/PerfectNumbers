"""Authenticate positive odd-pivot fibers with independent residue lifting; no source-side verifier."""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from BatchAudit import C,prime,losses,val,gsum,ORDER,B,Fraction,isqrt,prod,gcd
root=here.parent/'Matrix'/'EulerOdd';C.update(json.loads((root/'ExtraPratt.json').read_bytes()));x=json.loads((root/'Odd.json').read_bytes());total=0
for key,row in x.items():
    p,e=map(int,key.split(':'));t=row['t'];w=row['weight'];fs=[int(f) for f,z in row['firsts'].items() if z[1]]
    if not fs:continue
    assert prime(t) and t%4==1 and prime(p) and e%2==0;a=val(gsum(p,e),t);assert a>0 and t!=p
    dmax=max(fs)-a;os=[o for o in range(3,5101,2) if (t-1)%o==0];special=not os and t>5100
    assert t>5100 or 3**(t-1)>=t**w
    tab=[] if special or not dmax else losses(t,dmax,w,set(ORDER[:ORDER.index(p)])|{p,t})
    for f in fs:
        assert f%4==1 and f>=a;d=f-a;X=p**e*t**f;S=gsum(p,e)*gsum(t,f);assert S%4==2
        odd=S//2;D=odd//gcd(X,odd);assert gcd(D,X)==1
        F=prod([max(Fraction(1),Fraction(t**(w*min(j,d)),r**h)) for r,h,j in tab if isqrt(r)**2!=r],start=Fraction(1))
        assert max(Fraction(X*D),X*t**(w*d)/F,X*D*t**((w-1)*d)/F/p**e)>B or (special and d>0)
    total+=len(fs);print(key,fs)
print('All claimed odd fiber exclusions',total)
