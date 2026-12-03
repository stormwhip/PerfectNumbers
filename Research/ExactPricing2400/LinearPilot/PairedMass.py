"""Wider ordinary-mass proof on a frozen, size-bounded list of authentic input factors.
The choice of hints is not a premise. All divisibility, overlap, primality and Euler tests rechecked.
"""
import argparse,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import SmallBudget as S;import SatellitePrimes as SP
from DeepMediumCutoff import BOTH_R,BOTH_PIN,pinned
sys.path.insert(0,str(H.parents[1]/'Dec04Frontier2400/LinearWide/Paired'));from PrimeProof import tree
BASE_PRIME=SP.certified
from functools import cache
@cache
def prime(n):
    if n==1804791758304562548151:return SP.pocklington(n,((5989021929001369,1,2),))
    if n==1173922372300235340427:return SP.pocklington(n,((2,1,2),(3,1,2),(7,1,2),(23,2,2),(52836545697193057,1,2)))
    return tree(n,BASE_PRIME)

def run(k,q):
    S.need(__debug__ and k>0 and q>0,'bad scope');pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404]);book=json.loads((H/'MassOwnersPaired.json').read_bytes());hints={};sat=set();merged={}
    for r,e,ss in book+json.loads((H/'MassBoost.json').read_bytes()):merged.setdefault((r,e),set()).update(ss)
    book=[(r,e,sorted(ss)) for (r,e),ss in sorted(merged.items())]
    for r,e,ss in book:
        S.need((r,e) not in hints and prime(r) and r not in (31,3229) and e>0 and not e%2 and len(ss)==len(set(ss)),'bad donor row');hints[r,e]=ss
        for t in ss:
            S.need(prime(t) and t<10**q and S.D%t and S.sig(r,e)%t==0,'bad exact satellite');
            if t>=BOTH_R:sat.add(t)
    # Historical backend imports the large-prime registry lazily; restore it even if branch remains open.
    saved=SP.certified;SP.certified=prime
    try:met=S.verify(10**k,extras=hints,eu_min=10**q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,satellites=sat,distinct_free=True)
    finally:SP.certified=saved
    return dict(q=q,k=k,rows=len(hints),outer=len(sat),mass=met)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('k',type=int);p.add_argument('q',type=int);a=p.parse_args();print(json.dumps(run(a.k,a.q)))
