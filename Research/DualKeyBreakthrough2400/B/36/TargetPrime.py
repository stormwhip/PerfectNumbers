"""Generic scalar price for any actual small Euler prime qi, no row-output dependence on an untrue cap valuation."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *

def discounts(q,cap,h):
    fx,_,X,S,D,_=get_context(((3,6),(1093,2),(398581,h))); assert vp(S,q)==0
    oo=[o for o in divisors(q-1) if o%2 and o>1]; w=min([6,q-1]+[o-1 for o in oo]); loss={};mx=(B//X).bit_length();ks=[];t=q
    while t<=mx+1:ks.append(vp(t,q));t*=q
    # high-length shift is charged by disjoint r^(o(q^s−1)) units; order one needs only length. Each ordinary minimum-exponent loss has r<m since w<=o−1.
    assert all(5**(q**s-1)>=q**(w*s) for s in ks)
    for o in oo:
        e=o-1
        if e>mx or 5**e>=q**(w*cap):continue
        assert all(5**(o*(q**s-1))>=q**(w*s) for s in ks)
        dep=min(cap,3+2*(B//X).bit_length()//((q.bit_length()-1)*e))
        while dep<cap and any((z.bit_length()-1)*e<(B//X).bit_length() and z**e<=B//X for z in root_levels(q,o,dep)[-1][-1]):dep=min(cap,dep+2)
        for j,m,rr in root_levels(q,o,dep):
            if 5**e>=m**w:continue
            for r in rr:
                if r<5 or r%2==0 or r in fx or r==q or r in BAN:continue
                if (r.bit_length()-1)*e>=m.bit_length()*w or r**e>=m**w:continue
                if any(r!=t and r%t==0 for t in SMALL) or any(pow(r,o,t)==1 and (r%t!=1 or o%t==0) for t in BAN):continue
                if X*D*(r**e//gcd(r**e,D))>B or pow(2,r-1,r)!=1:continue
                loss[r]=max(loss.get(r,F(1)),F(m**w,r**e))
    return w,prod(loss.values(),start=F(1))

def main(h):
    X=3**6*1093**2*398581**h;data=json.loads((H/f'SmallPrice-{h}.json').read_bytes());qs=sorted({q for a,ls in data['small_rows'] for q in ls});caps={q:max(a for a,ls in data['small_rows'] if q in ls) for q in qs};wb={q:discounts(q,caps[q],h) for q in qs};rem=[(a,[q for q in ls if X*q**(a*(wb[q][0]+1))<=B*wb[q][1]]) for a,ls in data['small_rows']];rem=[x for x in rem if x[1]];print('remaining',rem,'q costs',[(q,w,floor10(U)) for q,(w,U) in wb.items()],flush=True);assert not rem
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);main(int(sys.argv[1]))
