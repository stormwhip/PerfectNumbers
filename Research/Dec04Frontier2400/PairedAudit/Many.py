"""Independent multi-receiver price recheck for the pinned 176-open h6 tree."""
from itertools import product
from fractions import Fraction as Fr
from functools import cache
from math import prod,gcd,isqrt
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from PairPrice import B,T,S,vp,roots
H=Path(__file__).resolve().parent.parent/'Root1930';anchor=43534329360652033
sm=[x for x in range(3,3001,2) if all(x%v for v in range(2,isqrt(x)+1))]

def check(a,p,e,targets=None,extra=(),add=(),override=None):
    rows={19:30,T:2,S[2]:6,anchor:a,p:e,**dict(add)} if override is None else dict(override);X=prod(r**h for r,h in rows.items());cap=B//X;zlist=[(r**(h+1)-1)//(r-1) for r,h in rows.items()];out=prod(zlist);odd=out//(out&-out);D=odd//gcd(odd,X);ext=cap//D
    gap={r:h-vp(out,r) for r,h in rows.items()};ts=sorted((r for r,h in gap.items() if h and r>cap.bit_length()+1),key=lambda r:r**gap[r],reverse=True)[:3] if targets is None else list(targets);assert len(ts)==len(set(ts)) and all(t in gap and gap[t]>0 and t>cap.bit_length()+1 for t in ts);M=prod(r**gap[r] for r in ts);deg=2*len(ts);fixed=any(h%2 for h in rows.values())
    def net(r,h):
        z=(r**(h+1)-1)//(r-1);vv={q:vp(z,q) for q in rows}
        if any(vv[q]>g for q,g in gap.items()):return None
        return Fr(r**h,prod(q**vv[q] for q in ts)**2)
    costs={};sp={}
    for r in sorted(set(sm)|set(extra)):
        if D%r:continue
        c=vp(D,r);h=c
        while r**(h-c)<=ext:
            if h%2==0 or not fixed and h%4==r%4==1:
                b=net(r,h);book=sp if h%2 else costs
                if b is not None:book[r]=min(b,book.get(r,b))
            h+=1
        assert r in costs
    loss={};er=Fr(1)
    for is_eu in ([False] if fixed else [True,False]):
        ini,step=(5,4) if is_eu else (2,2);cand=set()
        # For e<2*len(ts), use full CRT for every exact subset of nonzero valuations.
        for h in range(ini,deg,step):
            combos=[(0,1)]
            for q in ts:
                opts=[(0,1)]
                for d in range(2,h+2):
                    if (q-1)%d or (h+1)%d:continue
                    for j in range(1,gap[q]+1):
                        vals=[r for r in roots(q,d,j) if r**h<=cap]
                        if not vals:break
                        opts.extend((r,q**j) for r in vals)
                combos=[(w,u*v) for x,u in combos for y,v in opts if (w:=y+v*((x-y)*pow(v,-1,u)%u))**h<=cap]
            cand.update(r for r,m in combos if r>=3 and r**h<m*m)
        for q in ts:
            for d in range(2,cap.bit_length()+2):
                if (q-1)%d:continue
                h=next((hh for hh in range(ini,cap.bit_length()+1,step) if hh>=deg and (hh+1)%d==0),None)
                if not h or 3**h>cap:continue
                for j in range(1,gap[q]+1):
                    rs=roots(q,d,j);bound=min(cap,q**(j*deg)-1)
                    if min(rs)**h>cap:break
                    cand.update(r for r in rs if r**h<=bound)
        for r in cand-set(rows)-set(costs):
            if r<3 or r%2==0 or is_eu and r%4!=1 or any(r!=v and r%v==0 for v in sm[:20]) or pow(2,r-1,r)!=1:continue
            for h in range(ini,cap.bit_length()+1,step):
                if r**h>cap:break
                v=net(r,h)
                if v is not None and v<1:
                    if is_eu:er=max(er,1/v)
                    else:loss[r]=max(1/v,loss.get(r,1))
    raw=Fr(X*M*M)*prod(costs.values())/prod(loss.values());ref=max([er,*[costs[r]/v for r,v in sp.items()]]);lin=Fr(1)
    if not fixed:
        for index in product(*(range(gap[r]+1) for r in ts)):
            m=prod(r**i for i,r in zip(index,ts));q=max(3,2*m-1);s=Fr(m*m,q)
            if s<=lin:continue
            if any(((-z)%m or m)*q<=z for z in zlist):lin=s
            if q<=ext:lin=max(lin,min(s,Fr(3*M*m,2*q*q)*max([1,*costs.values()])))
    floor=raw/max(ref,lin);assert floor>B,(a,p,e);return len(str(floor.numerator//floor.denominator))-1

def main():
    report=json.loads((H/'Paired/H6Receipt.json').read_bytes());rem={(int(a),p,e) for a,(p,es) in report['remaining'].items() for e in es};assert len(rem)==176 and report['sha256']=='b0635a736f21a88ab42075156871a647f425f98cf22d3e132ee58646839f4dc2'
    cases=[tuple(r) for r in json.loads((H/'LeadCells/ManyH6Cases.json').read_bytes())];assert len(cases)==len(set(cases))==44 and set(cases)<=rem
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as pool:floors=list(pool.map(one,cases))
    print('PASS',len(cases),min(floors),len(rem-set(cases)))
def one(t):return check(*t)
if __name__=='__main__':main()
