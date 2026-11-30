"""Bit gate equal-order cubic roots followed by a tiny exact deficit bank; allocate all other odd orders to their own disjoint budget (2,2)."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from math import lcm

def price(h,cap,q=73):
    P=398581;rr=((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);fmax=(B//X).bit_length();C=h-1;w=2;loss={};assert P>fmax+1 and q**3>fmax+1
    def add(r,k,x,y):
        if r<5 or not r%2 or r in (*fx,q,*BAN):return
        f=r**k;M=x*y
        if f>=M*M or f*X*(D//gcd(f,D))>B or any(r!=d and r%d==0 for d in SMALL) or pow(2,r-1,r)!=1:return
        loss[r]=max(loss.get(r,F(1)),F(M*M,f))
    # 3,9 for q. For P use available odd orders. For each active primitive order o, charge exponent o-1 if <=3; else o-3. Each allocated >=2 supports one least representative per class. When both have the same order, jointly charge the two primitive flows against a single segment. For all active order combos certify total <=lcm-1. Length shifts at q overlap if q|o_P: in that case the row already has one unavoidable q length unit even when 
    # both basic orders contribute. Pay length shift separately from spare power if o_P>=73. If o_P=73, h budget=72, noncubic primitive segment=70; two leftover powers may be insufficient for weight2 at q unless r>=73, which follows from any eligible ordinary source (checked options for small r separately by lowering segment a little further).
    ordersq=[o for o in divisors(q-1) if o%2 and o>1];orders=sorted(set([o for o in divisors(P-1) if o%2 and o>1]+ordersq));dp={o:(max(2,o-15) if o%q==0 else max(2,o//2-1)) for o in orders}
    for x in [1]+[o for o in divisors(P-1) if o%2 and o>1]:
        for y in [1,*ordersq]:
            L=lcm(x,y);z=sum(dp[o] for o in {x,y}-{1});assert z<=L-1
            # For exact index 73^s | length. For positive primitive q order y (or q=1), reserve mass for LTE shift only when q actually supplies. v73(length) <=2.
            for s in (1,2):
                # exponent budget until the next lcm multiple. 5^(6)>73² when L includes 73, otherwise much larger.
                if L>fmax:continue
                n=lcm(L,q**s);assert 5**min(20,n-1-z)>=q**(2*s) if n-1-z<=20 else True,(x,y,s,n-1-z)
    vals={}
    for o in orders:
        g=dp[o];a1=(P-1)%o==0;a2=(q-1)%o==0
        if 5**min(g,10000)>=P**(2*C)*q**(2*cap) or g>fmax:continue
        # Only levels where minimal root to power allocated can enter absolute B/X; even without a true component of exponent g.
        def lv(t,c,ok):
            if not ok:return [(1,[0])]
            d=min(c,6+2*(B//X).bit_length()//((t.bit_length()-1)*g));
            while d<c and any((z.bit_length()-1)*g<(B//X).bit_length() and z**g<=B//X for z in root_levels(t,o,d)[-1][-1]):d=min(c,d+2)
            return [(1,[0])]+[(m,r) for j,m,r in root_levels(t,o,d)]
        for m,R1 in lv(P,C,a1):
            for n,R2 in lv(q,cap,a2):
                if m*n==1:continue
                M=m*n;inv=pow(m,-1,n)
                for r in R1:
                    for s in R2:
                        z=r+m*((s-r)*inv%n)
                        if z<5 or not z%2 or (z.bit_length()-1)*g>=2*M.bit_length():continue
                        if z**g<M*M:add(z,g,m,n)
        vals[o]=prod(loss.values(),start=F(1));loss.clear()
    return prod(vals.values(),start=F(1))

def run(h,Q=73):
    a=json.loads((H/f'HighTwo-{h}.json').read_bytes());ds=[int(k) for k,l in a['above_small_survivors'].items() if Q in l];U=price(h,max(ds),Q);X=3**6*1093**2*398581**h;remaining=[]
    for d in ds:
        t=vp(sig(Q,d),398581);assert sig(398581,h)%Q
        if X*Q**(3*d)*398581**(2*(h-1-t))<=B*U:remaining.append(d)
    print(h,Q,'Ufloor',floor10(U),'remainder alpha',remaining,flush=True);return remaining
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run(*map(int,sys.argv[1:]))
