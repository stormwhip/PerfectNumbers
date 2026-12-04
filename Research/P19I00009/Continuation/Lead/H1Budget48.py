"""Complete capped optional-source DP on the last four h1/v3=48 children."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'E')]
from H1Positive48 import FACTORS
import H1Positive66 as E
from H1DiscountBudget import anonymous, combined, optional_cap
from H1AbundanceBudget import costs, pareto


def jointly(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
    cols=anonymous(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps)
    opt=optional_cap(cols,(J,A),P.T,L)
    out=combined(named,opt,J,A)
    assert out is not None
    return out


def abundance_joint(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
    cols=anonymous(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,with_base=True)
    cap,charge=costs(P,fixed,parity)
    val=combined(named,pareto(cols,J,A,cap,charge,P.T,L),J,A)
    assert val is not None
    return val


def run(heights=(10,),cutoff=701,abundance=False):
    assert __debug__
    assert len(set(heights))==len(heights) and set(heights)<={6,10,12,16}
    for e in heights:
        ps=FACTORS[e]
        assert E.prod(ps)==E.P.R.C.sigma(5,e) and all(E.prime(p) for p in ps)
    return E.run(48,list(heights),extra_by_e=FACTORS,cutoff=cutoff,
                 combine=abundance_joint if abundance else jointly)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('v5',type=int,nargs='*'); p.add_argument('--cutoff',type=int,default=701)
    p.add_argument('--abundance',action='store_true')
    a=p.parse_args(); z=run(tuple(a.v5) or (10,),a.cutoff,a.abundance)
    if not a.v5 and a.cutoff==701 and not a.abundance:
        assert z['scope']==[18,1,48] and [r['v5'] for r in z['results']]==[10]
        assert all(r['closed'] and r['lower_floor']==2407 for r in z['results'])
    if a.v5==[12,16] and a.cutoff==701 and a.abundance:
        assert z['scope']==[18,1,48] and [r['v5'] for r in z['results']]==[12,16]
        assert [r['lower_floor'] for r in z['results']]==[2402,2406] and all(r['closed'] for r in z['results'])
    if a.v5==[6] and a.cutoff==1103 and a.abundance:
        assert z['scope']==[18,1,48] and [r['v5'] for r in z['results']]==[6]
        assert all(r['closed'] and r['lower_floor']==2404 for r in z['results'])
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
