"""Certified support/ordinary-height reductions in the h=9 and h=13 cells."""
from math import gcd, prod
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Profile import R, T, S, primes, LIVE

# These owners fit within the stock deterministic 64-bit primality check.
KNOWN = {9:(5,11,191,491,3571,4241,12611,13299301,3387025885365091),
         13:(5,43,4241,2890091,34695907)}

def calc(h):
    rows={19:30,T:18,S:h}
    reg=R.load_registry(R.HERE/'Registry.json')
    assert h in LIVE and h%4==1 and S%4==1 and all(reg(r) for r in rows)
    X=prod(p**e for p,e in rows.items()); Z=prod(R.C.sigma(p,e) for p,e in rows.items())
    assert Z%2==0 and Z%4
    D=(Z//2)//gcd(X,Z//2)
    lower=dict(rows)
    for p in KNOWN[h]:
        a=R.C.valuation(D,p)
        assert p not in rows and a and reg(p)
        lower[p]=a+a%2
    def over(s):return prod(R.C.sigma(p,e) for p,e in s.items()) > 2*prod(p**e for p,e in s.items())
    assert not over(lower)
    def insert(st,p,e):
        trial=dict(st);trial[p]=max(e,trial.get(p,0));return trial
    bans=[p for p in primes(500) if p not in lower and over(insert(lower,p,2))]
    bad3={}
    if 3 not in bans:
        for e in range(2,34,2):
            if over(insert(lower,3,e)):
                bad3[str(e)]=[]
                # Abundancy of 3^e is monotone; every larger even e fails.
                tail=e
                break
            z=R.C.sigma(3,e)
            forced=[]; trial=insert(lower,3,e)
            for p in primes(5000):
                if p in rows or z%p:continue
                a=R.C.valuation(D,p)+R.C.valuation(z,p)
                trial=insert(trial,p,a+a%2);forced.append(p)
            if over(trial):bad3[str(e)]=forced
        else:tail=None
    else:tail=2
    if tail is not None and all(str(e) in bad3 for e in range(2,tail,2)) and 3 not in bans:
        bans.append(3)
    return dict(h=h, mandatory_min={str(p):lower[p] for p in KNOWN[h]}, absent_bases=sorted(bans),
                v3_excluded_even=bad3, v3_excluded_tail=tail)

if __name__=='__main__':
    assert __debug__
    print(json.dumps([calc(h) for h in KNOWN],indent=2))
