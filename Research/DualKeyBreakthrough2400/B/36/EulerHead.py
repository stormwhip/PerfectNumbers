"""Enumerate exact Euler heights at the two old unconstrained 398581 terminal rows. No factorization of their output block and no presumed Euler location."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from High156 import K

def work(h):
    P=398581;rr=((3,6),(1093,2),(P,h));fx,_,X,S,Z,_=get_context(rr);V,E=price2(rr,P);cap=h-1;assert sig(P,h)==Z and all(Z%r for r in range(1+2*(h+1),10**6,2*(h+1)))
    # High Euler price for arbitrary ordinary subset and its primality role. Sum of Euler and all distinct fixed outputs: XD q^(alpha-c) sigma(q^alpha)/(2 root-target part) divides N.
    aa=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else 41
    small=100000;ps=bytearray(b'\1')*small;ps[:2]=b'\0\0';
    for t in range(2,isqrt(small-1)+1):
        if ps[t]:ps[t*t:small:t]=bytes(1+(small-1-t*t)//t)
    primes=[q for q in range(5,small,4) if ps[q] and q not in fx and q not in BAN and gcd((q+1)//2,prod(BAN))==1];upper=[];miss=[]
    for alpha in range(aa,2000,4):
        assert 5**2001*X*Z>B or X*5**2001>B
        # For alpha>=2001, if q>=small then X q^alpha>B; otherwise q outside Z, and selected Euler output costs at least q^alpha/(2 times all root supply). Use the same true S filter rather than assuming the first inequality suffices.
        # if q>=small and X q^alpha>B then all q below sieve have been enumerated. Before that threshold retain if universal bound fails.
        if X*small**alpha<=B:miss.append(alpha);continue
        left=[]
        for q in primes:
            if X*Z*q**alpha>B:break  # q<small is outside Z
            z=sig(q,alpha)//2
            if gcd(z,prod(BAN))!=1:continue
            vs={r:vp(z,r) for r in fx}
            if any(vs[r]>fx[r]-vp(S,r) for r in fx):continue
            U=prod(r**v for r,v in vs.items());
            if X*Z*q**alpha*(z//U)>B:continue
            if V*q**alpha>B*P**(2*vs[P]):continue
            # q^alpha inflow all from nonfixed ordinary sources if small. For every q=1 mod 4 use only the smallest odd order tariff, at most 2; frozen price2 handles all h>=2 (strict superset).
            left.append(q)
        if left:upper.append((alpha,left))
    print(h,'height tail bound',max([a for a,_ in upper]+miss,default=aa-4),'final',upper[-4:],flush=True);return {'kept_unscanned':miss,'small_rows':upper}
if __name__=='__main__':sys.set_int_max_str_digits(0);assert __debug__;h=int(sys.argv[1]);x=json.loads(json.dumps(work(h)));path=H/f'Heights-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
    else:assert x==json.loads(path.read_bytes())
