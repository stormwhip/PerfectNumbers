"""Final h66 (P,A)=(2,2): cap anonymous discounts by exact prepaid blocks."""
import argparse,json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66P2 import A,E,P,R,Roles,setup,state
import Carrier as C
from Carrier import output,project,carrier
from TightBank import cost as tight_cost
from H72V2Child2 import FACTORS


def projection(targets='PA',cut=100001):
    parent,sp=setup();assert 2 in sp['spectrum']
    rows,names,ts=state(parent,2,targets);X,out,D=E.state(rows)
    assert ts=={'P':(Roles.T,Roles.S,P),'PA':(Roles.T,Roles.S,P,A),'A':(Roles.T,Roles.S,A)}[targets]
    assert prod(FACTORS)==R.C.sigma(A,2) and set(FACTORS)<=set(names)
    unknown=D//prod(p**R.C.valuation(D,p) for p in names)
    blocks=Roles.peeled(rows,D,names)
    assert blocks is not None and prod(z for _,_,z in blocks)==unknown
    assert all(gcd(z,w)==1 for i,(_,_,z) in enumerate(blocks) for _,_,w in blocks[i+1:])
    cap=R.B//(X*(D//max(z for _,_,z in blocks)))
    assert cap<=R.B//X
    mod=Roles.V
    old_low,old_high=mod.small_rows,mod.high
    assert not any(e%2 for e in rows.values())
    # For each anonymous r, the other blocks and named components of D are
    # already reserved independently of r^e. Discarding the largest whole
    # unknown block minimizes the held mass for every possible placement.
    # The wrapper leaves named rows, target thresholds and exact state alone.
    def low(t,g,e,c):
        from time import monotonic
        a=monotonic();r=old_low(t,g,e,min(c,cap))
        print(json.dumps(dict(census='low',height=e,count=len(r),seconds=round(monotonic()-a,2))),flush=True)
        return r
    def high(p,g,c,d,eu):
        from time import monotonic
        a=monotonic();r=old_high(p,g,min(c,cap),d,eu)
        print(json.dumps(dict(census='high',receiver=p,count=len(r),seconds=round(monotonic()-a,2))),flush=True)
        return r
    print(json.dumps(dict(anonymous_cap_bits=cap.bit_length(),named_cap_bits=(R.B//X).bit_length())),flush=True)
    mod.small_rows=low;mod.high=high
    from time import monotonic
    a=monotonic()
    try:
        cost=tight_cost(rows,ts,names,details=True)
    finally:
        mod.small_rows=old_low;mod.high=old_high
    print(json.dumps(dict(cost_done=True,seconds=round(monotonic()-a,2),raw_floor=len(str(int(cost[0])))-1)),flush=True)
    original=mod.cost
    def memo(r,t,o=(),*,details=False):
        assert r==rows and tuple(t)==ts and set(o)==set(names) and details
        return cost
    mod.cost=memo
    parity=C.parity
    C.parity=lambda z,k:parity(z,k,cut=cut)
    try:
        data=output(rows,ts,names)
    finally:
        mod.cost=original;C.parity=parity
    print(json.dumps(dict(pricing_done=True,coords=len(data['coords']),interior=len(data['interior']),named=len(data['named_open']))),flush=True)
    env,pairs,free,scans,cuts=project(data)
    report=dict(scope=[12,66,P,2,A,2],targets=ts,gaps=data['gaps'],unknown_cap_bits=cap.bit_length(),
                interior=len(data['interior']),named=len(data['named_open']),free=len(free),pairs=pairs,env=list(map(len,env)),
                indices=[d for _,d,_ in blocks],free_scans=scans,prefix_cuts=cuts)
    print(json.dumps(report),flush=True)
    return data,env,free,report


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--targets',choices=('P','A','PA'),default='PA');ap.add_argument('--carrier',action='store_true');ap.add_argument('--cut',type=int,default=100001);a=ap.parse_args()
    assert 100001<=a.cut<=30000001
    data,env,free,report=projection(a.targets,a.cut)
    if a.carrier:
        from hashlib import sha256
        for i,v in enumerate(env):
            if not v:continue
            z=carrier(data,i,v,budget=350000,early=False)
            rem=z.pop('remaining');assert len(rem)<=z['open']
            z['sample_divisors']=sum(l==u and c==d for j,e,l,u,c,d,m in rem)
            z['sample_interval_digits']=[(len(str((u-l)//m+1)),len(str((d-c)//m+1))) for j,e,l,u,c,d,m in rem]
            z['sample_sha256']=sha256(json.dumps(rem,separators=(',',':')).encode('ascii')).hexdigest()
            print(json.dumps(z),flush=True)
