"""Independent bounds and exact census identities used to partition alpha=5 origin."""
from collections import Counter
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(HERE))
import NearOrigin31 as n
from NearOriginAbundance import previous as previous_three


def load(path,digest=None):
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    if digest and sha256(raw).hexdigest()!=digest:
        raise ValueError('bad historical predecessor digest')
    return json.loads(raw,object_pairs_hook=n.unique_object)


def eligible(q):
    return (q%4==1 and gcd(q*(q+1),n.BANS*n.P*n.S)==1 and n.prime(q)
            and gcd(n.sig(q),n.BANS)==1)


def main():
    if not __debug__:
        raise SystemExit('assertions must be enabled')
    d=R/'Dec02Frontier2400'
    # Below 1000, enumerate directly without trusting the small_q_live lookup.
    small=[q for q in range(3,1001,2) if eligible(q)]
    pin_small=load(d/'Origin05SmallFactors.json')['trees']
    assert small==[29,281,337,421,617,701,757,953] and set(map(str,small))==pin_small.keys()
    assert [r for r in range(1,7) if n.sig(r)%7]==[1]
    rest=[q for q in range(1009,10**7,84) if eligible(q)]
    pin_near=load(d/'Origin05NearFactors.json')['trees']
    assert len(rest)==17301 and set(map(str,rest))==pin_near.keys()
    old=n.scope(); older=previous_three(old)
    assert len(old)==17372 and old.keys().isdisjoint(rest) and len(older)==4+14802+144+1365
    assert all(q%3==2 for q in old) and all(q%3==1 for q in rest)
    for q in [*small,*rest,*old]:
        assert gcd(q,n.X*n.D)==1 and q not in n.REFUNDS
    # The published separate zero-actual-return tail. The premium applies to
    # q>10^8 and no named forest is charged in this comparison.
    L=(n.getk(n.bank(),268,101)+15)//16
    assert L==237
    F=n.X**40*n.D**5*n.Y**78*10**1680
    Z=n.B**40*2**(2*L)
    assert F*(10**8+1)**200>Z
    # Euler may occupy a rough block; c≤5 gives exponent 175 instead of 200.
    assert F*(10**11+1)**175>Z
    print(json.dumps({'small':len(small),'nearMod3One':len(rest),'nearMod3Two':len(old),
        'throughTenMillion':len(small)+len(rest)+len(old),'zeroReturnAboveHundredMillion':'excluded'},sort_keys=True))


if __name__=='__main__':
    main()
