"""Exact block/size reconnaissance for the exterior linear branch (18,32)."""
from fractions import Fraction
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'D'))
from Exterior48 import T,S,R,O,ratio_data,losses,strip
from BigPrime import PrimeRegistry
from functools import cache


NEW=139865333555215418414870895127016861
LARGE=24789415294654435103032063407488683244488101847716996375664078980700207
COMPLETE=(55639,3832039673364211,LARGE,NEW)

def registry():
    old=O.owner_registry()
    proof=PrimeRegistry(json.loads((H/'H32OwnerRegistry.json').read_bytes())['ecpp'])
    assert proof(NEW) and proof(LARGE)
    return cache(lambda p: proof(p) if p in (NEW,LARGE) else old(p))


def verify(paid=False, *, fully=False, domains=False):
    rows={19:30,T:18,S:32}
    known=tuple(map(int,json.loads((H/'C/LinearOwners.json').read_bytes())['32']))
    if paid or fully:
        checked=registry()
        O.owner_registry=lambda:checked
        known+=COMPLETE if fully else (NEW,)
        assert R.C.sigma(S,10)%NEW==0
        if fully:
            sigma=lambda e:R.C.sigma(S,e)
            assert 67*prod(COMPLETE[:3])*sigma(2)*sigma(10)==sigma(32)
    assert all(O.owner_registry()(p) for p in {*rows,*known})
    X,D,ext,g,k,ordinary,_,opts=ratio_data(rows,known)
    assert set(known)<=ordinary.keys() and all(D%p==0 for p in known)
    A={h:R.C.sigma(S,h) for h in (2,10,32)}
    assert A[32]%(A[2]*A[10])==0
    parts=[strip(z,rows.keys()|ordinary.keys()) for z in (R.C.sigma(T,18),A[2],A[10],A[32]//(A[2]*A[10]))]
    assert prod(parts)==strip(D,ordinary)
    assert all(gcd(x,y)==1 for i,x in enumerate(parts) for y in parts[:i])
    debt=[(1 if isqrt(z)**2==z else next((d for d in range(3,10001,2) if R.C.valuation(z,d)%2),10001)) for z in parts]
    B=R.B; bank=losses(T,S,g,k,B//X,tuple(rows.keys()|ordinary.keys()),False)[0]
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(ordinary.values()),bank)
    minimum={r:min(a[1] for a in z) for r,z in opts.items()}; E=prod(minimum.values())
    outside=B//(X*(D//prod(parts))*E)
    counts=[0,0]; ranges={}; by_block=[{} for _ in parts]
    for j,v in product(range(g+1),range(k+1)):
        M=T**j*S**v; lo=max(3,2*M-1)
        solo=min(ext//E,int(B*M*M/raw))
        if solo<lo:continue
        counts[0]+=1; named=False
        for r,cols in opts.items():
            for (i,u),e,C,z in cols:
                if i+j>g or u+v>k:continue
                a=min(solo,ext//(E//minimum[r]*e),int(B*M*M*ordinary[r]/(raw*z)),C//((-C)%M or M))
                if a>=lo:named=True
        counts[1]+=named
        for ix,Z in enumerate([*parts,1]):
            if ix<len(parts) and Z==1:continue
            paid=(prod(parts)//Z)*(prod(debt)//(debt[ix] if ix<len(parts) else 1))
            cap=outside//paid
            min_return=Fraction(2*lo*lo)*raw/(3*B*M*M)
            max_return=(3*cap-1)//(2*lo*lo)
            for i,u in product(range(g-j+1),range(k-v+1)):
                H0=T**i*S**u
                if not min_return<=H0<=max_return:continue
                mid=ranges.setdefault(ix,{'coords':set(),'shapes':0,'requires_topup':0,'base_smaller_than_return':0})
                mid['coords'].add((j,v)); mid['shapes']+=1
                if ix<len(parts):
                    key=(i,u); prev=by_block[ix].get(key,lo)
                    by_block[ix][key]=min(prev,lo)
                if 2*lo*H0<=3*Z:continue
                mid['requires_topup']+=1
                topup=(cap//Z)//lo
                mid['base_smaller_than_return']+=topup<H0
    if fully:
        assert parts[1:]==[1,1,1]
        assert 4 not in ranges
    if domains:
        assert fully and counts[1]==0
        assert len(ranges)==1 and ranges[0]['shapes']==ranges[0]['base_smaller_than_return']
        return parts[0],outside,by_block[0]
    return {'scope':[18,32],'block_decimal_floors':[len(str(z))-1 for z in parts],'parity_debt':debt,
            'unit_blocks':[i for i,z in enumerate(parts) if z==1],
            'solo_coordinates':counts[0],'named_emitter_coordinates':counts[1],
            'anonymous_by_block':{z:{**r,'coords':len(r['coords'])} for z,r in sorted(ranges.items())}}

if __name__=='__main__':
    assert __debug__
    print(json.dumps(verify('--paid' in sys.argv,fully='--fully-paid' in sys.argv),indent=2))
