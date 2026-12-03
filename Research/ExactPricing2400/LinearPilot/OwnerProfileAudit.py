"""Exact opt-in audit for the K136 free-owner branch experiments."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SmallBudget import H,D,sig,need,verify
from SatellitePrimes import certified
from DeepMediumCutoff import BOTH_R,BOTH_PIN,pinned

BASE_HINTS=('DeepMediumFactors.json','SatelliteFactors.json','DeepSatelliteFactors.json','FinalSatelliteFactors.json')
PROFILES=({3:6,1093:2,398581:4,1866871:4,41:16,5:2,71:12,7547:4},
          {3:22,1001523179:2,61:12,47:28,5:2,787:4,6101:4})


def load(name):
    rows=json.loads((H/name).read_bytes());out={}
    for r,a,ps in rows:
        need((r,a) not in out,'duplicate source')
        out[r,a]=ps
    return out


def inputs(Q):
    out={}
    for n in (*BASE_HINTS,'OwnerProfile136.json'):
        for row,ps in load(n).items():out[row]=sorted(set(out.get(row,()))|set(ps))
    need(all(type(p) is int and 2<p<Q and certified(p) and D%p and sig(r,a)%p==0
             for (r,a),ps in out.items() for p in ps),'invalid or shared ordinary satellite')
    return out,sorted({p for ps in out.values() for p in ps if p>=BOTH_R})


def branch_lower(profile):
    hints={k:ps for k,ps in load('OwnerProfile136.json').items() if profile.get(k[0])==k[1]}
    need(all(r<10**544 and certified(r) and D%r and a>0 and a%2==0 for r,a in profile.items()),'invalid named input owner')
    missing={p for ps in hints.values() for p in ps}-profile.keys()
    return prod(r**a for r,a in profile.items())*prod(p*p for p in missing)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--budget',type=int,default=136)
    p.add_argument('--exponent',type=int,default=544)
    p.add_argument('--all',action='store_true',help='run full exact mass DFS, not just the named branch check')
    a=p.parse_args();Q=10**a.exponent
    out,sat=inputs(Q)
    ms=[branch_lower(profile) for profile in PROFILES]
    need(ms[0]>10**324 and all(m>10**136 for m in ms),'named branch threshold')
    print('named branch mass floors',[len(str(m))-1 for m in ms],'satellite count',len(sat),flush=True)
    if a.all:
        pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
        print(verify(10**a.budget,extras=out,eu_min=Q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,
                     satellites=sat,distinct_free=True),flush=True)
