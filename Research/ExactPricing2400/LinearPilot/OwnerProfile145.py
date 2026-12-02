"""Frozen exact K145/Q539 mass extension by one named selected-owner profile."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OwnerProfile142 import inputs as baseline
from SmallBudget import D,P,S,need,sig,verify
from SatellitePrimes import certified
from DeepMediumCutoff import BOTH_R,BOTH_PIN,pinned

PROFILE={3:102,5:2,61:4,21491:4,131:6,127:12,137:10}
EXTRA={(21491,4):(1361081,1011185971),(131,6):(189967,211093),(127,12):(12346432697,1437263292796553)}


def execute(K,Q):
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    hints,_=baseline(Q)
    need(all(r not in (P,S) and r<Q and certified(r) and D%r and a>0 and a%2==0 for r,a in PROFILE.items()),'bad selected profile')
    for (r,a),ps in EXTRA.items():
        need(PROFILE.get(r)==a and all(p<Q and D%p and certified(p) and sig(r,a)%p==0 for p in ps),'bad profile hint')
        hints[r,a]=sorted(set(hints.get((r,a),()))|set(ps))
    missing={p for ps in EXTRA.values() for p in ps}-PROFILE.keys()-{P,S}
    m=prod(r**a for r,a in PROFILE.items())*prod(p*p for p in missing)
    need(m>10**145,'named profile unresolved');print('profile input mass floor',len(str(m))-1,flush=True)
    sat=sorted({p for ps in hints.values() for p in ps if p>=BOTH_R})
    met=verify(K,extras=hints,eu_min=Q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,satellites=sat,distinct_free=True)
    return dict(Q=str(Q),K=str(K),owner_cap=BOTH_R-1,both=BOTH_PIN,satellites=sat,mass=met)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--compare',type=Path)
    a=ap.parse_args();z=execute(10**145,10**539)
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'mass receipt mismatch')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',z['mass'],flush=True)
