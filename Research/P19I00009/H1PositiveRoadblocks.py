"""Finite least-additional-prime bounds for all surviving positive h1 heights."""
from math import gcd,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1ReturnCarrier import CAP,F,S,R,state,load
from H1CycloRough import sieve,tree,divisors,strip


def run():
    assert __debug__
    prev=load('H1ReturnCarrierReceipt.json'); orig=load('H1F18Receipt.json'); p=load('H1Positive3ReturnsReceipt.json')
    heights=prev['survivors']; assert prev['scope']==orig['scope']==p['scope']==[18,1]
    assert sorted(heights+[h for h,_ in prev['excluded']])==p['survivors']
    assert heights==sorted(set(heights)) and len(heights)==prev['remaining'] and F[S]==1 and S%4==1
    bans=set(orig['conditional_bans']); assert all(e>=6 and e%2==0 for e in heights)
    ps=sieve(CAP); root=tree(ps); cuts=[]; covered=[]; other=[]
    for e in heights:
        fixed={**F,3:e}; X,out,D=state(fixed)
        known=set(divisors(D,root)); assert known.isdisjoint({*fixed,2,*bans})
        assert gcd(strip(D,known),root[0])==1
        paid=X*prod(q**(c+c%2) for q in known for c in [R.C.valuation(D,q)])
        assert paid<=R.B
        num=out*prod(known); den=X*prod(q-1 for q in known)
        if num>=2*den:other.append(e);continue
        options=[q for q in ps if 2<q<100000 and q not in fixed and q not in bans and q not in known]
        def test(i):
            a,b,m=num,den,paid
            for j in range(i,len(options)):
                q=options[j]
                if m*q*q>R.B:return a<2*b,j-i,q
                m*=q*q;a*=q;b*=q-1
            raise AssertionError('incomplete prime range')
        # Reserve the named owners only. Rough D owners are still among the
        # unknown primes, and their abundance and size are included here.
        if test(0)[0]:cuts.append(e);continue
        # Use modest candidates for a starting bracket, preserving finite table.
        hi=next(i for i,q in enumerate(options) if q>=30000)
        if not test(hi)[0]:other.append(e);continue
        lo=0
        while hi-lo>1:
            i=(hi+lo)//2
            if test(i)[0]:hi=i
            else:lo=i
        good,k,stop=test(hi); assert good
        covered.append([e,options[hi],hi,k,stop,len(known)])
    assert sorted(cuts+other+[x[0] for x in covered])==heights
    return dict(scope=[18,1],positive_only=True,prior=len(heights),closed=cuts,bounds=covered,unbounded=other)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1PositiveRoadblocksReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
