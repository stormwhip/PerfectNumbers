"""Disjoint Euler-split source congruence in the root 3 families: when q|sigma(r^e) and P^u|sigma(r^e), separate the forced exact geometric factors whenever their orders differ."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from math import lcm

def solve(h):
    P=1093 if h==256 else 398581;rr=((3,6),(P,h)) if h==256 else ((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);cap=h-vp(S,P);V,E=price2(rr,P);f,dk=(11,80) if h==256 else (8,45);base=json.loads((H/f'Local-{h}-{f}-{dk}-Tax.json').read_bytes());
    # An Euler-emitting ordinary r^e, e+1 odd, has d=ord_q(r)|e+1. If d proper divisor, h>=3d-1 and r^e> (2q/3)^3. When q is too large this forces d=e+1; any positive P-target order divides d (or e+1 length if order1). Since q==-1 mod P, P cannot divide q-1 at positive j, hence length shift for P is impossible when d=e+1.
    # If positive P-order o equals d, then P^u q divides Phi_o(r), and floor r^(o-1)>2qP^u/3 remains. If proper divisor, write e+1>=3o and r^(o-1)>=2P^u/3. Also Phi_e(r) contributes q, orthogonal remainder. For o=3, q=1 mod3 required if r's order is multiple3 and thus incompatible with q=-1 mod3.
    new={}; shared={};
    for sj,ls in base.items():
        j=int(sj);pwj=P**j
        for i,a in ls:
            m=pwj*1093**i*3**a;Q=2*m-1
            # When Euler residue has a>0, q−1 is coprime to3; thus an emitter forcing full order must have 3∤(e+1). Cheapest cubic supplier is then impossible for that emitter, allowing an upgraded target cost just on its own row.
            if not a or j<dk or X*Q*(2*Q)**3<=27*B:new.setdefault(j,[]).append([i,a]);continue
            data=[o for o in divisors(P-1) if o>1 and o%2 and o%3 and o<=B.bit_length() and (5 .bit_length()-1)*(o-1)<B.bit_length()]
            @cache
            def source(v):
                if not v:return 1
                if v in shared:return shared[v]
                best=B+1
                for o in data:
                    k=o-1
                    for z in root_levels(P,o,v)[-1][-1]:
                        if z<5:z+=P**v
                        if not z%2:z+=P**v
                        if (z.bit_length()-1)*k>=B.bit_length():continue
                        best=min(best,z**k)
                shared[v]=best;return best
            got=False
            for ins in (False,True):
                W=P**(h+1);Y=pwj;K=X*D*Q;O=1 if ins else R0;Z=D//R0 if ins else 1
                if ins and K*Q*Y>B*max(W,Q)*(W//Y+4):continue
                for v in range(cap-j+1):
                    cost=max((2*Q*P**v+2)//3,source(v));
                    if K*O*cost>B*Z:continue
                    if V*Q*cost>B*Y**2*P**(2*v):continue
                    got=True;break
                if got:break
            if got:new.setdefault(j,[]).append([i,a])
    print('true order new',h,sum(map(len,base.values()))-sum(map(len,new.values())),flush=True);return new
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h=int(sys.argv[1]);v=json.loads(json.dumps(solve(h)));path=H/f'Orders-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(v,separators=(',',':'))+'\n',encoding='utf8')
    else:assert v==json.loads(path.read_bytes())
