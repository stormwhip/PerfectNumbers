"""Fully authenticated secondary output and exact Euler-position projection for (18,14)."""
import json
from math import prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H32Preflight import O,R,S,T,PrimeRegistry
from Linear import price

P=8697154726449031414182830831431
FACTORS=(3,11,13,223,491,691,1741,3571,12611,206803,13299301,P)
CHAIN=[[P,5689423691093801,3095577,0,[4551706417092402357530195457472,3867050376148587364710067304120]],[2809542365267937358611703,-1078955334025,17816547,0,[2763693865111572086764378,1349819995614009319074991]]]


def run(factors_only=False, h=14):
    assert __debug__ and h in (12,14,16,18)
    extra=json.loads((HERE/f'H{h}F18Registry.json').read_bytes()) if h in (16,18) else {}
    factors={12:(79,53717,204969389,189520712551,3360409849031,61098401334555443),14:FACTORS,
             16:(103,443,46328231,57608503197161083,*map(int,extra)),
             18:(19,229,761,4000789151,*map(int,extra))}[h]
    fixed={19:30,T:18,S:h}; base=O.owner_registry(); certs={str(P):CHAIN,**extra}; ecpp=PrimeRegistry(certs)
    def prime(q):return ecpp(q) if str(q) in certs else base(q)
    assert all(prime(q) for q in (*fixed,*factors))
    assert prod(factors)==R.C.sigma(S,h) and len(set(factors))==len(factors)
    assert R.C.sigma(19,30)==T and R.C.sigma(T,18)%S==0
    z={'scope':[18,h],'secondary_factors':factors}
    if not factors_only:
        O.owner_registry=lambda:prime
        forced=tuple(p for p in factors if p not in fixed)
        a,b,hi,roles,peaks=price(fixed,forced)
        z.update(old_floor=len(str(int(a)))-1,price_floor=len(str(int(b)))-1,
                 named_nonlinear_floor=len(str(int(hi)))-1, role_floors=roles, role_peaks=peaks,
                 closed=b>R.B)
    return z

if __name__=='__main__':
    h=next((x for x in (12,16,18) if f'--h{x}' in sys.argv),14)
    print(json.dumps(run('--factors-only' in sys.argv,h),indent=2))
