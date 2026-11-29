"""Quantify applicability only, not the number of excluded OPN roots."""
if not __debug__:
    raise RuntimeError('Run verification without -O')
from pathlib import Path
from collections import Counter
import json
from math import isqrt, gcd, prod


# Discovery data only; every factor is certified below, not trusted.
FAC={
 (19,18):[2,2,3,3,5,7,7,7,19,127,199,523,29989,236377],
 (19,30):[2,2,3,5,5,7,7,7,11,19,31,61,127,151,211,271,911,2251,1081291,2460181],
 (19,46):[2,2,5,19,47,277,691,2347,2531,16497763013,1335495402823,156832034288392140949],
 (11,16):[2,2,2,2,2,3,11,17,61,7321,6304673],
 (11,18):[2,2,3,3,3,7,11,19,37,590077,1772893],
}
SUB={156832034288392140949:[2,2,3,3,23,22993,33967,242522261]}


def certify(n,fac):
    assert prod(fac)==n-1
    for q in set(fac):
        if q in SUB:
            certify(q,SUB[q])
        else:
            assert q >= 2 and all(q%d for d in range(2,isqrt(q)+1))
        # A Pocklington witness for each prime power in n-1, F=n-1.
        assert any(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1 for a in range(2,100))


def classify(p,e):
    n = e+1
    assert 1 < p < 10000 and n > 2 and (p,n) not in {(3,5),(7,4),(18,3)}
    r = (p**n-1)//(p-1)
    for d in range(2,isqrt(n)+1):
        if n % d == 0:
            f = (p**d-1)//(p-1)
            assert 1 < f < r and r % f == 0
            return 'composite:index'
    for d in range(2,1001):
        if 1 < d < r and r % d == 0:
            return 'composite:divisor'
    for a in (2,3,5,7,11,13,17):
        if 1 < a < r and pow(a,r-1,r) != 1:
            return 'composite:Fermat'
    if isqrt(r) <= 10**6:
        assert all(r % d for d in range(2,isqrt(r)+1))
        return 'prime:trial'
    if (p,e) in FAC:
        certify(r,FAC[p,e])
        return 'prime:Pocklington'
    return 'unresolved'


def main():
    f=Path(__file__).resolve().parents[2]/'AstraFinalAfternoon2400'/'OpenFrontier.json'
    rows=json.loads(f.read_text(encoding='utf-8'))['ByRoot']
    counts=Counter()
    act=[]
    for p,rec in rows.items():
        groups={}
        for e in rec['Keys']:
            k=classify(int(p),e)
            counts[k]+=1
            groups.setdefault(k,[]).append(e)
            if (e+1)%3==0:
                act.append((int(p),e))
        if groups:
            print(p,groups)
    envelope={p:[e for e in r['Keys'] if gcd(e+1,15)>1] for p,r in rows.items()}
    print('3-present requires a separate exponent >=6:',sum(map(len,envelope.values())),envelope)
    assert sum(map(len,envelope.values()))==14
    print('aggregate',dict(counts))
    print('root Phi3 active:',len(act),act)
    assert counts == Counter({'composite:divisor':10,'composite:index':9,'composite:Fermat':20,'prime:Pocklington':5,'prime:trial':6})
    assert sum(counts.values())==50 and len(act)==8


if __name__=='__main__':
    main()
