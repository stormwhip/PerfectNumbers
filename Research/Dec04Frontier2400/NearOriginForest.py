"""Cold deeper forests for fifth-power Euler pairs still open in NearOrigin31.

Each row has two branches: h=2, and all even h>=4. Children are charged
only in the square branch; using globally distinct owners allows us to
multiply lower bounds without requiring the discarded branch's children.
"""
from collections import Counter
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import NearOrigin31 as n

FIRST = HERE/'NearOrigin31.json.gz'
FIRST_SHA256 = '536f113ab4ec278cf82bbb5ea1ebae93aa3e7642cf5e1e35f83f0029da58d208'
SECOND = HERE/'NearOriginForest.json.gz'


def data(path):
    raw = gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes()
    return json.loads(raw, object_pairs_hook=n.unique_object)


@cache
def banned_or_base(r):
    return gcd(r,n.X*n.D*n.BANS)!=1 or r in n.REFUNDS


@cache
def row_price(r,children_cost):
    low = n.net(r,2)[0]
    z = r*r+r+1
    if gcd(z,n.BANS)!=1:
        if children_cost != 1:
            raise ValueError('impossible square branch may not spend named owners')
        return low
    square = Fraction(r**40, (n.P**n.value(z,n.P)*n.S**n.value(z,n.S))**39)
    branch = min(square*children_cost, n.net(r,4)[0]) if children_cost != 1 else low
    if branch < low:
        raise ValueError('branch price inconsistent with inherited minimum')
    return branch


def cost(q,roots):
    used = {q}

    def children(nodes, output, depth):
        if type(nodes) is not list or depth > 8 or len(nodes)>100:
            raise ValueError('forest outside supported range')
        charge = Fraction(1)
        for r,child in nodes:
            if (type(r) is not int or not 2 < r < 2**64 or r in used or
                    banned_or_base(r) or not n.prime(r) or output%r):
                raise ValueError(f'bad or overlapping owner {r}')
            used.add(r)
            if child and gcd(r*r+r+1,n.BANS)!=1:
                raise ValueError('owner declared on impossible square branch')
            charge *= row_price(r,children(child,r*r+r+1,depth+1) if child else Fraction(1))
        return charge

    return children(roots,n.sig(q),0)


def prior_pairs(path=FIRST, qualified=None):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != FIRST_SHA256:
        raise ValueError('first packet digest mismatch; replay the pinned first packet separately')
    first = json.loads(gzip.decompress(raw),object_pairs_hook=n.unique_object)
    if (first['lo'],first['hi']) != (n.LOW,n.HIGH):
        raise ValueError('wrong first packet scope')
    allowed = (n.scope() if qualified is None else qualified).keys()
    keys = set()
    for k in first['pairs']:
        q = int(k)
        if str(q) != k or q not in allowed or q in n.PRIOR:
            raise ValueError(f'invalid or non-incremental first packet key: {k}')
        keys.add(q)
    if len(keys) != 14802 or not n.PRIOR <= allowed:
        raise ValueError('wrong predecessor coverage')
    return keys | n.PRIOR


def replay(path=SECOND):
    if not __debug__:
        raise ValueError('inherited price kernel requires assertions')
    qualified = n.scope()
    prior = prior_pairs(qualified=qualified)
    rows = data(path)
    hits = Counter()
    for key, roots in rows.items():
        q=int(key)
        if str(q)!=key or q not in qualified or q in prior:
            raise ValueError(f'out-of-band or previously excluded pair {q}')
        if not n.passes(q,qualified[q],cost(q,roots)):
            raise ValueError(f'no strict contradiction at q={q}')
        hits[qualified[q]] += 1
    return {'new':sum(hits.values()),'openInFirstBand':len(qualified)-len(prior)-sum(hits.values()),
            'byReturn':{f'{i},{j}': v for (i,j),v in sorted(hits.items())}}


if __name__=='__main__':
    print(json.dumps(replay(Path(sys.argv[1]) if len(sys.argv)>1 else SECOND),sort_keys=True))
