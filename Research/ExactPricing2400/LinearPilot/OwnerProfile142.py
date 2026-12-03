"""Cold opt-in mass proof/pilot beyond K136, with exact named-profile hints."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OwnerProfileAudit import inputs as baseline
from SmallBudget import H,D,P,S,need,sig,verify
from SatellitePrimes import certified
from DeepMediumCutoff import BOTH_R,BOTH_PIN,pinned

Q=10**542
K=10**142


def inputs(q=Q):
    out,_=baseline(q)
    rows=json.loads((H/'OwnerProfile142.json').read_bytes())
    for profile,hints in rows:
        known=dict(profile)
        need(len(known)==len(profile) and all(r not in (P,S) and r<q and a>0 and a%2==0 and certified(r) and D%r for r,a in profile),
             'invalid named profile owners')
        for r,a,ps in hints:
            need(known.get(r)==a and all(type(p) is int and 2<p<q and certified(p) and D%p and sig(r,a)%p==0 for p in ps),
                 'invalid profile source or hint')
            out[r,a]=sorted(set(out.get((r,a),()))|set(ps))
        forced={p for r,a,ps in hints for p in ps}-known.keys()-{P,S}
        floor=prod(r**a for r,a in profile)*prod(p*p for p in forced)
        need(floor>10**144,'named profile does not exceed trial mass')
        print('profile input mass floor',len(str(floor))-1,flush=True)
    return out,sorted({p for ps in out.values() for p in ps if p>=BOTH_R})


def execute(K=K,Q=Q):
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    hints,sat=inputs(Q)
    met=verify(K,extras=hints,eu_min=Q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,satellites=sat,distinct_free=True)
    return dict(Q=str(Q),K=str(K),owner_cap=BOTH_R-1,both=BOTH_PIN,satellites=sat,mass=met)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--budget',type=int,default=142)
    p.add_argument('--exponent',type=int,default=542)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    p.add_argument('--profiles-only',action='store_true')
    a=p.parse_args()
    if a.profiles_only:inputs(10**a.exponent);raise SystemExit(0)
    result=execute(10**a.budget,10**a.exponent)
    if a.compare:need(result==json.loads(a.compare.read_bytes()),'mass receipt mismatch')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(result,f,indent=1);f.write('\n')
    print('COMPLETE',result,flush=True)
