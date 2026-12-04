"""Offline check of the complete secondary output factorization, f12/h26 only."""
import json
from math import prod
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Check import R19, T, sig, state, vp

S=130027
ROWS={19:30,T:12,S:26}
BLOCKS={3:(3,7,7,829,138739),
        9:(3,37,42003469,10191858769,101704394863),
        27:(3,1449429361360993,25958850469752537310073559634216717897834473395192746299584905312022821360183)}


def check():
    assert __debug__
    sys.path.insert(0,str(R19.parents[1]/'ProofTreeV22'))
    from BigPrime import PrimeRegistry,prime64
    packet=json.loads((H/'H26Registry.json').read_bytes())
    assert packet['schema']=='V22ECPP1'
    registry=PrimeRegistry(packet['ecpp'])
    factors=set(q for col in BLOCKS.values() for q in col)
    big={q for q in factors if q>=2**64}
    assert set(map(int,packet['ecpp']))==big
    assert all(registry(q) if q in big else prime64(q) for q in factors | {S})
    X,out,D=state(ROWS)
    n={d:(S**d-1)//(S**(d//3)-1) for d in BLOCKS}
    assert all(prod(BLOCKS[d])==n[d] for d in BLOCKS)
    assert prod(n.values())==sig(S,26) and D%sig(S,26)==0
    old=json.loads((R19/'Receipt.jsonl').read_bytes().splitlines()[-1]); assert 26 in old['open_seconds']['12']
    return {'scope':[12,26],'closed':False,'secondary_factorization_complete':True,
            'sigma_factors':[[str(q),vp(sig(S,26),q)] for q in sorted(factors)],
            'bounded_target_digits':len(str(prod(BLOCKS[27][1:]))),
            'new_large_ECPP_subjects':[str(q) for q in sorted(big)],
            'floor10_X_D_XD':[len(str(z))-1 for z in (X,D,X*D)]}


if __name__=='__main__':
    print(json.dumps(check(),indent=2))
