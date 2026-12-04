"""Exact local owner-height partitions in the anchor-2/x4 primary square."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import FIXED,OUTPUT,T,problem,registry,sigma,split
from X8Abundance import classes,ratio

P,Q=1499871706587055654567639,2703064314151380546266527


def run():
    import H6LocalBans
    z=H6LocalBans.run();assert z['whole_h6_forbids']==5 and ratio(7,2)>1
    p,_,B,st,c=problem(4);_,st,c=next(z for z in split(B,st,c,p) if z[0]==2)
    assert c.d%27==0 and all(c.d%a==0 for a in (13,43)) and dict(st.exact)[19]==30
    # v3>=3 means v3>=4 because 3 is not an Euler base.
    from fractions import Fraction
    assert Fraction(z['seven_floor'])>2
    f=OUTPUT[4][2];assert sigma(p,2)==prod(f) and all(registry()(r) for r in f)
    prime=tuple(T.O.primes(3000));bank=set(FIXED[4])|set(prime)|set(f)
    def named(a):
        s=tuple(sorted(q for q in bank if a.d%q==0));assert all(registry()(q) for q in s)
        return s
    base=named(c);bans={5,7};candidate={17,23,29,31}
    assert not candidate.intersection(base) and not candidate.intersection(dict(st.exact))
    b=classes(B,st,c,base,bans);assert b
    for r in candidate:
        assert all(v*ratio(r,1 if eu is None and r%4==1 else 2)>2 for eu,(v,_) in b.items())
    bans|=candidate
    out={}
    for q in (P,Q):
        live=[];result={}
        for e,ch,a in split(B,st,c,q):
            live.append(e)
            bad=sorted(r for r in bans if a.sigma%r==0)
            if bad:result[str(e)]=dict(closed=True,banned_output=bad);continue
            n=named(a);targets=classes(B,ch,a,n,bans);prices=[]
            for eu,(_,opts) in targets.items():
                px=a.x*a.d*prod(r**(E[0]-T.R.C.valuation(a.d,r)) for r,E in opts.items())
                prices.append((eu,px))
            result[str(e)]=dict(closed=all(x>B for _,x in prices),
                                minima=[[eu,len(str(x))-1] for eu,x in prices])
        out[str(q)]=dict(owner=q,live=live,results=result,open=[e for e in live if not result[str(e)]['closed']])
    return dict(scope=[2,6,2,719850697,4,p,2],bans=sorted(bans),axes=out,status='OPEN',new_original_exclusions=[])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');opt=ap.parse_args();z=run()
    if opt.check:assert z==json.loads(Path(__file__).with_name('X4LocalReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
