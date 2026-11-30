"""Check lower colour surplus of external ordered roots and the simultaneous internal A tax.
Independently validate every terminal against a specific premium, never multiply paths.
"""
import json
from fractions import Fraction as F
from math import prod
from functools import cache
from OrderedCheck import H,ps,X,prime,sig,upper,A

def v(y):
    n=0
    while y%7==0:n+=1;y//=7
    return n
@cache
def cost(p,h):
    y=sig(p,h)
    if y%3==0:return None
    j=v(y);phi=p*p+p+1;t=v(phi);mult=(phi//7**t)**7 if p%3==2 and t>0 and (h+1)%3==0 else 1
    return F(p**((8 if p%3==2 else 1)*h)*mult,7**(23*j))
@cache
def mincost(p,H):
    t=v(p*p+p+1);k=8 if p%3==2 else 1;h=H;best=None
    while True:
        f=cost(p,h);best=f if best is None else min(best,f) if f is not None else best;h+=2
        if best is not None and p**(2*k)*(h+1)**23>=(h+3)**23 and p**(k*h)*best.denominator>=best.numerator*(h+1)**23*7**(23*t):return best

def main(power=142):
    lim=10**power;roots=[p for p in ps if p<=73];counts=[0,0];labels=set()
    def visit(r,nd,rows,free):
        labels.update(set(rows)|free)
        if min(set(rows)|free)<r or ({3,19}&(set(rows)|free)):return
        fs=[cost(p,h) for p,h in rows.items()];
        if None in fs:return
        value=prod(fs)*prod(mincost(p,2) for p in free)
        if nd is True:
            ab=F(sig(7,906),X)*prod(F(sig(p,h),p**h) for p,h in rows.items())*prod(F(sig(p,2),p*p) for p in free)
            assert value>lim or ab>2 or (not free and upper(tuple(sorted(rows.items())),r)<2);counts[0]+=1;return
        p=nd['p'];h=nd['stop'];assert p in free and h>=2 and h%2==0 and value/mincost(p,2)*mincost(p,h)>lim;counts[1]+=1
        assert set(map(int,nd['row']))<=set(range(2,h,2)) and all(str(j) in nd['row'] or sig(p,j)%3==0 for j in range(2,h,2))
        for hs,(vs,ch) in nd['row'].items():
            j=int(hs);assert all(z!=7 and prime(z) and A%z and sig(p,j)%z==0 for z in vs);visit(r,ch,{**rows,p:j},(free|set(vs))-set(rows)-{p})
    for r in roots:visit(r,json.loads((H/f"{'Ordnet160' if power==142 else 'Color'+str(power)}-{r}.json").read_bytes()),{}, {r})
    assert all((q+1)%7**241 and (q*q+q+1)%7**7 for q in labels)
    C=10**7;assert C**3>7**23 and C**134>7**23 and C**59>7**254 and C**58>7**278
    print('N^8 : external colour surplus >10^',power,'; terminal/tails',counts,'independent internal A^1/2 tax on all nondesignated rows')
if __name__=='__main__':
    import sys
    assert __debug__;main(int(sys.argv[1]) if len(sys.argv)>1 else 142)
