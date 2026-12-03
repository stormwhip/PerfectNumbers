"""Cold composition, only against the named full h6 V22 tree with 176 exact open rows.
Completeness of any later replacement tree must be rechecked separately; do not add its counts.
"""
from pathlib import Path
import json,sys,hashlib,gzip
from math import prod
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ManyTargets import R,O,state,cost
from BigPrime import PrimeRegistry,prime64
from functools import cache
P=H.parent/'Paired'; ANCHOR=43534329360652033

def prepare():
    # Use named, already stock-checked primality chains; a hint not among these is refused.
    table={}
    for f in sorted([*(P.glob('*Owners.json')),*(H.parent/'F2H6').glob('*Registry.json')]):table.update(json.loads(f.read_bytes()).get('ecpp',{}))
    @cache
    def reg(n):return O.registry()(n) or (str(n) in table and PrimeRegistry({str(n):table[str(n)]})(n))
    return reg

def run():
    assert __debug__;z=json.loads((P/'H6Receipt.json').read_bytes());assert z['open']==176 and z['closed']==74820
    base={(int(a),p,e) for a,(p,es) in z['remaining'].items() for e in es};assert len(base)==176
    # The scope is tied to an independently replayed V22 root, not a recovered producer log.
    assert z['sha256']=='b0635a736f21a88ab42075156871a647f425f98cf22d3e132ee58646839f4dc2' if 'sha256' in z else z.get('tree_sha256')=='b0635a736f21a88ab42075156871a647f425f98cf22d3e132ee58646839f4dc2'
    packet=json.loads((H/'ManyH6Cases.json').read_bytes());closed=set();reg0=O.owner_registry;O.owner_registry=lambda:reg
    try:
        reg=prepare();floors=[]
        for a,p,e in packet:
            cell=(a,p,e);assert cell in base-closed
            rows={19:30,R.T:2,R.SECOND[2]:6,ANCHOR:a,p:e};X,out,D=state(rows);ts=tuple(r for r in rows if r>(R.B//X).bit_length()+1 and rows[r]>R.C.valuation(out,r));
            # Explicit choice of receiver count and ranking from input integers, not rounded logs.
            if len(ts)>3:ts=tuple(sorted(ts,key=lambda r:r**(rows[r]-R.C.valuation(out,r)),reverse=True)[:3])
            hi,lo,info=cost(rows,ts);assert hi>R.B and lo>R.B;closed.add(cell);floors.append(len(str(min(hi,lo).numerator//min(hi,lo).denominator))-1)
    finally:O.owner_registry=reg0
    return dict(full=len(base),closed=len(closed),floor=min(floors),remaining=sorted(base-closed))
if __name__=='__main__':print(json.dumps(run()))
