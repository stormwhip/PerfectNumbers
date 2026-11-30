"""All high Euler at large heights for the two remaining p=398581 branches: globally bound Euler p-flow by its base times an enumerated constant, then certify each small actual Euler base's inflow."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from TargetPrime import discounts
from FermatJoint import run as pow5

def K(P,cap,X):
    lim=B//X;mx=lim.bit_length()+1;L=1
    while L*P<=mx:L*=P
    kk=1
    for o in divisors(P-1):
        if o<2 or o%4==0:continue
        e=max(5,o-1)
        if (5 .bit_length()-1)*e>=lim.bit_length() or 5**e>lim:continue
        dep=min(cap,5+2*lim.bit_length()//((P.bit_length()-1)*e));
        while dep<cap and any((z.bit_length()-1)*e<lim.bit_length() and z**e<=lim for z in root_levels(P,o,dep)[-1][-1]):dep=min(cap,dep+2)
        for j,m,r in root_levels(P,o,dep):
            z=min(r)
            if (z.bit_length()-1)*e>=lim.bit_length() or z**e>lim:break
            kk=max(kk,(m+z-1)//z)
    return kk*L

def run(h):
    P=398581;rr=((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);V,E=price2(rr,P);cap=h-1;kt=K(P,cap,X);limit=10**5;ps=[q for q in range(5,limit,4) if q not in fx and q not in BAN and gcd((q+1)//2,prod(BAN))==1 and prime(q)];assert all(D%q for q in ps); assert X*D*5**2001>B and X*limit**2001>B
    upper=[];ms=[];qb={}
    for a in range(5,2001,4):
        if a<=225:ms.append(a);continue
        if V*limit**(a-2)<=B*kt**2:ms.append(a);continue
        ls=[]
        for q in ps:
            if X*D*q**a>B:break
            if V*q**(a-2)>B*kt**2:break
            z=sig(q,a)//2
            if gcd(z,prod(BAN))>1:continue
            vs={r:vp(z,r) for r in fx}
            if any(vs[r]+vp(S,r)>k for r,k in fx.items()):continue
            if V*q**a>B*P**(2*vs[P]) or X*D*q**a*(z//prod(r**v for r,v in vs.items()))>B:continue
            ls.append(q);qb[q]=a
        if ls:upper.append([a,ls])
    print('large unchecked upper',max(ms),'cap',kt,'small candidate q',sorted(qb),flush=True);tar={}
    for q,cap in qb.items():
        tar[q]=discounts(q,cap,h)
    result={};Fermat={5,17,257,65537}
    for a,ls in upper:
        zs=[]
        for q in ls:
            w,U=tar[q]
            if X*q**(a*(w+1))>B*U:continue
            if q in Fermat:
                # q receives solely from ordinary r=1 mod q, h>=q^v-1. Per-unit marginal floor ((2q+1)^(q-1)) valid even without distinct-layer prices.
                if X*q**a*(2*q+1)**((q-1)*a)>B:continue
            zs.append(q)
        if zs:result[a]=zs
    print('high',h,'free cap',max(ms),'exact residual',result,flush=True);return {'Hensel_K':kt,'unbounded_small_exponent_ceiling':max(ms),'above_small_survivors':result}
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h=int(sys.argv[1]);v=json.loads(json.dumps(run(h)));path=H/f'HighTwo-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(v,separators=(',',':'))+'\n',encoding='utf8')
    else:assert v==json.loads(path.read_bytes())
