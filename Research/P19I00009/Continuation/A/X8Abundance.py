"""Certified local abundance domains for the unfixed-Euler x8 quartic."""
import argparse,json
from fractions import Fraction as F
from functools import lru_cache
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8Axis import problem,registry,split,T,FIXED,OUTPUT,sigma


@lru_cache(None)
def ratio(p,e):return F(sigma(p,e),p**e)


def classes(B,st,a,owners,bans):
    """None labels an Euler prime outside the owner set (not a missing Euler)."""
    X=dict(st.exact)
    old=F(a.sigma,a.x)
    if any(a.sigma%q==0 or q in X or q in owners for q in bans):return {}
    hs={p:tuple((e,sigma(p,e)) for e,_,_ in split(B,st,a,p)) for p in owners}
    base={}
    for eu in (None,*(p for p in owners if p%4==1 and not st.euler)):
        # Independent minima only: ignoring paired constraints relaxes feasibility.
        opts={p:tuple(e for e,y in hs[p] if (e%2!=0)==(p==eu) and all(y%q for q in bans)) for p in owners}
        if not all(opts.values()):continue
        v=old*prod(ratio(p,E[0]) for p,E in opts.items())
        if v<=2:base[eu]=(v,opts)
    return base


def run():
    p,_,B,st,a=problem(8)
    _,st,a=next(v for v in split(B,st,a,p) if v[0]==4)
    assert not st.euler
    # 5 is the global h6 ban. 7 is excluded by compulsory 3^4 already here.
    import H6LocalBans
    certificate=H6LocalBans.run()
    assert certificate['whole_h6_forbids']==5 and F(certificate['seven_floor'])>2
    X=dict(st.exact);assert X.get(19)==30 and X.get(3) is None and a.d%81==0
    assert all(a.d%q==0 and q not in X for q in (13,43))
    verify=registry();bank=tuple(T.O.primes(3000))
    owners=tuple(sorted(q for q in set(bank)|set(FIXED[8])|set(OUTPUT[8].get(4,())) if a.d%q==0));assert all(verify(q) and q not in X for q in owners)
    bans={5,7};history=[]
    candidate=set(bank)-{2}-set(X)-set(owners)
    for _ in range(8):
        base=classes(B,st,a,owners,bans)
        fresh={q for q in candidate-bans if all(v*ratio(q,1 if eu is None and q%4==1 else 2)>2 for eu,(v,_) in base.items())} if base else set()
        history.append(dict(euler=list(base),bans_added=sorted(fresh),minima=[[[p,E[0]] for p,E in opts.items()] for v,opts in base.values()]))
        if not fresh:break
        bans|=fresh
    else:raise ValueError('local abundance fixed point guard')
    # Individual height p^e: add certified small sigma obligations on top of
    # the fixed debt. Unknown support is allowed independent relaxed parity.
    def conditioned(eu,opts,p,e):
        s=sigma(p,e);D={q:T.R.C.valuation(s,q) for q in bank if q>2 and s%q==0}
        v=F(a.sigma,a.x)*ratio(p,e)
        for q,E in opts.items():
            need=T.R.C.valuation(a.d,q)+D.pop(q,0)
            if q==p:
                if e<need:return False
                continue
            k=next((i for i in E if i>=need),None)
            if k is None:return False
            v*=ratio(q,k)
            if v>2:return False
        for q,k in D.items():
            if q in X:
                if k>X[q]-T.R.C.valuation(a.sigma,q):return False
                continue
            rate=min(k+(1-k)%4,k+k%2) if eu is None and q%4==1 else k+k%2
            v*=ratio(q,rate)
            if v>2:return False
        return True
    fixed=[];three=[]
    for eu,(_,opts) in base.items():
        z=tuple(e for e in opts[3] if conditioned(eu,opts,3,e));three.extend(z)
        fixed.append(dict(euler=eu,three=list(z)))
    assert set(three)=={4}
    _,st,a=next(v for v in split(B,st,a,3) if v[0]==4)
    assert a.sigma%81==0
    return dict(scope=[2,6,2,719850697,8,p,4],status='OPEN',owner=3,owner_exact=4,
                mandatory=list(owners),history=history,placement_domains=fixed,bans=sorted(bans),new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8AbundanceReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
