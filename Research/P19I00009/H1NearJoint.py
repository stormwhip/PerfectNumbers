"""Couple affordable forced-owner returns in the near-threshold h1 remainder."""
from functools import cache
from math import gcd,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Near import run as near
from H1Roadblock import F,O,R,state
from H1F18 import T,S

OWNER_CAP=100000

@cache
def sigma(p,e):return R.C.sigma(p,e)


def run():
    assert __debug__
    parent=near(); assert parent==json.loads((H/'H1NearReceipt.json').read_bytes())
    ps=tuple(sorted(set(O.primes(OWNER_CAP))|{4241})); reg=O.owner_registry()
    assert max(ps)<=OWNER_CAP
    labels=tuple(p for p in ps if 5<p<150 and p not in F)
    labels_parent=json.loads((H/'H1Support31Receipt.json').read_bytes())['least_extra_prime_labels']
    assert len(labels)==31 and labels==tuple(labels_parent)
    assert len({(p,e) for p,e,_ in parent['near_open']})==len(parent['near_open'])
    z=project(parent['near_open'],labels,ps,reg)
    return dict(scope=[18,1],fixed_v3=0,remaining_pairs=parent['remaining_pairs']-len(z['excluded']),**z)


def project(pairs,labels,ps,reg,extra_reserve=None,*,known_support=None):
    # Any callback must bound additional incremental mass on bases outside
    # the fixed and DP-owner sets; XD has already prepaid all of D.
    assert len({(p,e) for p,e,_ in pairs})==len(pairs)
    cuts=[]; survivors=[]; stats=dict(owner_columns=0,candidate_rows=0,transitions=0)
    for p,e,_ in pairs:
        assert p in labels
        fixed={**F,p:e}; X,out,D=state(fixed); room=R.B//(X*D)
        bans=prod((3,*(q for q in labels if q<p)))
        assert gcd(D,bans)==1 and all(reg(q) for q in fixed)
        debts=tuple(h-R.C.valuation(out,q) for q,h in fixed.items())
        guards=tuple(q**(b+1) for q,b in zip(fixed,debts))
        support=tuple(q for q in ps if D%q==0) if known_support is None else tuple(known_support(D))
        assert len(set(support))==len(support) and all(D%q==0 for q in support)
        owners={q:R.C.valuation(D,q) for q in support}
        assert all(reg(q) for q in owners) and not set(owners)&set(fixed)
        reserve=prod(q for q,c in owners.items() if c%2)
        if extra_reserve is not None:reserve*=extra_reserve(fixed,D,owners)
        if reserve>room:cuts.append([p,e,'parity']);continue
        # Divide each payable upgrade by its own parity contribution.
        # The product of all such costs may not exceed this prepaid budget.
        budget=room//reserve
        table={tuple(0 for q in fixed):1}
        for q,c in sorted(owners.items(),reverse=True):
            exponent=c+c%2; extra=1; col={}
            while extra<=budget:
                stats['candidate_rows']+=1; z=sigma(q,exponent)
                if gcd(z,bans)==1 and all(z%m for m in guards):
                    v=tuple(R.C.valuation(z,r) for r in fixed)
                    col.setdefault(v,extra)
                extra*=q*q;exponent+=2
            stats['owner_columns']+=1
            update={}
            for a,cost in table.items():
                for v,x in col.items():
                    stats['transitions']+=1; w=cost*x
                    b=tuple(i+j for i,j in zip(a,v))
                    if w<=budget and all(i<=j for i,j in zip(b,debts)) and w<update.get(b,budget+1):update[b]=w
            table=update
            if not table:break
        if not table:cuts.append([p,e,'joint_owner_capacity'])
        else:survivors.append([p,e,len(str(X*D*reserve*min(table.values())))-1,len(table)])
    assert len(cuts)+len(survivors)==len(pairs)
    return dict(selected=len(pairs),excluded=cuts,survivors=survivors,stats=stats)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((H/'H1NearJointReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
