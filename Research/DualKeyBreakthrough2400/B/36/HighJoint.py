"""Joint primitive-price allocation for P and a small exact Euler q on two P-h branches. Includes equal orders and independent length shifts; integer LP-free."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from itertools import product
from math import lcm
@cache
def price(q,cap,H):
    P=398581;w1=2;w2=2;X=3**6*1093**2*P**H;fix={3,1093,P,q};c1=H-1;c2=cap;budget=B//X;total=floor10(F(budget));groups=[];hm=budget.bit_length();smax=0
    while q**(smax+1)<=hm+1:smax+=1
    # Both targets are small relative to exponent caps except q may have length shift. q may divide some o_P (e.g. 73), in which case multiplying lcm by q overcounts a budget; remove such q from the length shift charge, allowing its full share as a loss for each participating P row. Instead use the fully general frozen price() routine (its genuine rows and actual lengths handle all overlaps).
    # For using a fictitious max exponent for q not actually fixed, validate interval by adding q only as TARGET in the bank, not using its exact sigma row to limit flow or search. Implement its threshold search below directly.
    def enum(qs,cs,ws):
        E={};span=sum(ws);cx={P:c1,q:c2}
        def charge(r,h):
            if r in fix or r in BAN or r<5 or not r%2 or any(r!=d and r%d==0 for d in SMALL):return
            if any(exact_supply(r,h,d,0)>0 for d in BAN):return
            vv=[exact_supply(r,h,z,c) for z,c in zip(qs,cs)]
            if any(x>c for x,c in zip(vv,cs)):return
            lim=prod(z**(w*u) for z,w,u in zip(qs,ws,vv));mass=r**h
            if mass>=lim or mass>budget or pow(2,r-1,r)!=1:return
            E[r]=max(E.get(r,F(1)),F(lim,mass))
        def reps(r,m,h,lim):
            r+=max(0,(5-r+m-1)//m)*m
            while less(r,h,lim):charge(r,h);r+=m
        def local(z,c,w,h):
            yield 1,0,1
            v=vp(h+1,z)
            if v:yield z,1,z**(w*v)
            for o in divisors(gcd(h+1,z-1)):
                if o>1:
                    for j,m,rs in root_levels(z,o,c-v):
                        for y in rs:yield m,y,z**(w*(j+v))
        for h in range(2,span,2):
            for (m,x,a),(n,y,b) in product(local(qs[0],cs[0],ws[0],h),local(qs[1],cs[1],ws[1],h)):
                r=x+m*((y-x)*pow(m,-1,n)%n);reps(r,m*n,h,a*b)
        for z,c,w in zip(qs,cs,ws):
            smax=0
            while z**(smax+1)<=hm+1:smax+=1
            for h in range(span+span%2,hm+1,2):
                s=vp(h+1,z)
                if s:reps(1,z,h,z**(span*s))
            for o in divisors(z-1):
                if o<3 or not o%2 or o-1>hm or (5 .bit_length()-1)*(o-1)>=span*c*z.bit_length() or 5**(o-1)>=z**(span*c):continue
                start=((max(span,2)+o)//o)*o-1
                if start%2:start+=o
                dep=min(c,5+2*budget.bit_length()//((z.bit_length()-1)*max(2,start)))
                while dep<c and any((r.bit_length()-1)*start<budget.bit_length() and r**start<=budget for r in root_levels(z,o,dep)[-1][-1]):dep=min(c,dep+2)
                for j,m,rs in root_levels(z,o,dep):
                    high=min(budget+1,z**(span*min(c,j+smax)))
                    for r in rs:
                        for h in range(start,hm+1,2*o):
                            if not less(max(5,r),h,high):break
                            s=vp(h+1,z)
                            if j+s<=c:reps(r,m,h,min(budget+1,z**(span*(j+s))))
        return prod(E.values(),start=F(1))
    return w2,enum((P,q),(c1,c2),(w1,w2))

def run(h):
    z=json.loads((H/f'HighTwo-{h}.json').read_bytes());l={int(a):qs for a,qs in z['above_small_survivors'].items()};P=398581;X=3**6*1093**2*P**h;qs=sorted({q for v in l.values() for q in v});Q={};
    for q in qs:
        if q>100 or q==5:Q[q]=(0,F(1));continue
        cap=max(a for a,v in l.items() if q in v);w,U=price(q,cap,h);Q[q]=(w,U);print('q',q,'w',w,'Ufloor',floor10(U),flush=True)
    left={}
    for a,ls in l.items():
        for q in ls:
            w,U=Q[q];g=vp(sig(q,a),P);assert vp(sig(P,h),q)==0
            if w==0:left.setdefault(a,[]).append(q);continue
            if X*q**(a*(w+1))*P**(2*(h-1-g))<=B*U:left.setdefault(a,[]).append(q)
    print('h',h,'ceiling',max([225,*left]),'remain',left,flush=True);return left
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h=int(sys.argv[1]);r=json.loads(json.dumps(run(h)));path=H/f'HighJoint-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf8')
    else:assert r==json.loads(path.read_bytes())
