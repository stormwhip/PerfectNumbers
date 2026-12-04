"""Reconstruct root compulsory mass; unproved prime candidates stay anonymous."""
import json
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import sys

H = Path(__file__).resolve().parent
R = H.parent
sys.path[:0] = [str(R/'ProofTreeV22')]
from BigPrime import load_registry, certify_ecpp, prime64

Q = 109912203092239643840221
OPEN_BEFORE = (1,2,4,5,6,8,9,10,12,13,16,17,18,20,22,24,25,26,28,30,33,36,37,38,40,42)


def sigma(p, e):
    return (p**(e+1)-1)//(p-1)


def main():
    assert __debug__
    stock = load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')
    assert Q == sigma(19,18) and stock(Q)
    data = json.loads((H/'RootData.json').read_bytes())
    assert set(data) == {'schema','extra_ecpp','rows'} and data['schema']=='P19ROOT1'
    ext = {int(p) for p,chain in data['extra_ecpp'].items() if certify_ecpp(int(p), chain)}
    assert len(ext)==len(data['extra_ecpp'])
    assert set(map(int,data['rows']))==set(OPEN_BEFORE)
    results = {}
    for t in OPEN_BEFORE:
        rec = data['rows'][str(t)]
        X = 19**18*Q**t
        D0 = sigma(Q,t)//(1+t%2)
        d = D0//gcd(D0,19**18)
        assert gcd(d,X)==1
        roots = {int(p):e for p,e in rec['roots'].items()}
        assert all(p>2 and p%2 and e>0 for p,e in roots.items())
        raw_blocks = rec['residual']
        assert all(j>1 and (t+1)%j==0 and n>1 for j,n in raw_blocks)
        assert prod(p**e for p,e in roots.items())*prod(n for _,n in raw_blocks)==D0
        proved = {p:e for p,e in roots.items() if prime64(p) or p in ext or stock(p)}
        assert all(D0%p**e==0 and D0%p**(e+1)!=0 for p,e in proved.items())
        unknown = D0//prod(p**e for p,e in proved.items())
        # Contact with proven labels was checked by exact valuations. No claim
        # about squarefreeness or pairwise coprimality of the other blocks.
        def mini(p,e):
            even = e+e%2
            return even if t%2 or p%4!=1 else min(even,e+(1-e)%4)
        single = [(p,e,mini(p,e)) for p,e in proved.items() if p!=19]
        ordinary_product = prod(p for p,e,h in single if h>e)
        eligible = [p for p,e,h in single if t%2==0 and p%4==1 and e%2==1]
        # Each eligible odd valuation must be raised by one, except possibly
        # at the single Euler prime. Allow it to save the largest premium.
        floor = X*d*ordinary_product*(prod(eligible)//max(eligible,default=1))
        results[t] = dict(fixed=[[19,18],[Q,t]], M_floor10=len(str(X*d))-1,
                          certified_parity_floor10=len(str(floor))-1,
                          root_euler_slot='Q' if t%2 else 'EXTERIOR_TO_FIXED_PREFIX',
                          mandatory_certified=[(p,e) for p,e in sorted(proved.items()) if p!=19],
                          unknown_odd_digits=0 if unknown==1 else len(str(unknown)),
                          unknown_sha256=None if unknown==1 else sha256(str(unknown).encode()).hexdigest())
    print(json.dumps(results,indent=2))


if __name__=='__main__':
    main()
