"""Exact mandatory-owner output obstruction on the h1/v3=0 least-prime cover."""
from functools import cache
from math import gcd,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Support31 import run as cover
from H1Roadblock import F,O,R,state

@cache
def sigma(p,e):return R.C.sigma(p,e)


def run(joint=False):
    assert __debug__
    parent=cover()
    assert parent==json.loads((H/'H1Support31Receipt.json').read_bytes())
    ps=tuple(O.primes(1000))+(4241,)
    reg=O.owner_registry(); assert len(set(ps))==len(ps) and all(reg(p) for p in ps)
    keep={}; cuts=[]; windows=0; checked=0; bounds=[]
    for i,p in enumerate(parent['least_extra_prime_labels']):
        bans=(3,*parent['least_extra_prime_labels'][:i]); forbidden=prod(bans)
        keep[str(p)]=[]
        for e in parent['open'][str(p)]:
            rows={**F,p:e}
            X,out,D=state(rows); room=R.B//(X*D)
            assert all(D%q for q in bans)
            debt={r:h-R.C.valuation(out,r) for r,h in rows.items()}
            forced={r:R.C.valuation(D,r) for r in ps if D%r==0}
            mins={r:r**(c%2) for r,c in forced.items()}; reserved=prod(mins.values())
            if reserved>room:
                cuts.append([p,e,'ordinary_parity']);continue
            blocked=None; capacities=tuple(q**(b+1) for q,b in debt.items()); exact_min=1
            # Book parity for the other compulsory owners; only the proposed
            # row's own upgrade is replaced by its full incremental cost.
            for r,c in sorted(forced.items(),key=lambda v:-v[0]):
                windows+=1
                cap=room//(reserved//mins[r]); h=c+c%2; extra=mins[r]
                while extra<=cap:
                    checked+=1
                    z=sigma(r,h)
                    if gcd(z,forbidden)==1 and all(z%power for power in capacities):
                        exact_min*=extra;break
                    h+=2;extra*=r*r
                else:
                    blocked=r;break
            if blocked is not None:cuts.append([p,e,blocked])
            elif joint and exact_min>room:cuts.append([p,e,'joint_minimum'])
            else:
                keep[str(p)].append(e)
                if joint:bounds.append([p,e,len(str(X*D*exact_min))-1])
    before=parent['stats']['open']; after=sum(map(len,keep.values()))
    assert before==after+len(cuts)
    z=dict(scope=[18,1],fixed_v3=0,initial_pairs=before,remaining_pairs=after,
           checked_owner_windows=windows,checked_exponents=checked,excluded=cuts,open=keep)
    if joint:z['joint_floors']=bounds
    return z


if __name__=='__main__':
    joint='--joint' in sys.argv; z=run(joint)
    if '--check' in sys.argv:
        receipt='H1OwnerGuardJointReceipt.json' if joint else 'H1OwnerGuardReceipt.json'
        assert z==json.loads((H/receipt).read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
