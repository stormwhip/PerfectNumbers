"""Disjoint near-origin forests with exact source multiplicity and finite head."""
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import NearOriginForest as baseline
n=baseline.n

MAX_HEAD=12
FILE=HERE/'NearOriginMultiplicity.json.gz'
SECOND_SHA256='b07d754acae26f8c2c8213211cff688ab3ac962200b383f80c37dd3d250bb3c3'


@cache
def root_min(r,l):
    return n.net(r,max(2,l+(l%2)))[0]


def replay_row(q, owner_tree):
    used={q}

    def forest(items,source,depth):
        if type(items) is not list or len(items)>80 or depth>8:
            raise ValueError('invalid owner forest')
        result=Fraction(1)
        for r,head,branches in items:
            if (type(r) is not int or not 2<r<2**64 or r in used or
                baseline.banned_or_base(r) or source%r or not n.prime(r)):
                raise ValueError('invalid or reused owner')
            if type(head) is not int or not 0<=head<=MAX_HEAD or type(branches) is not dict:
                raise ValueError('invalid finite head')
            used.add(r)
            v=n.value(source,r)
            low=max(2,v+v%2)
            if head==0:
                if branches:
                    raise ValueError('leaf has branch records')
                row=root_min(r,low)
            else:
                top=low+2*head
                candidates=[root_min(r,top)]
                legal=set()
                for h in range(low,top,2):
                    z=(r**(h+1)-1)//(r-1)
                    if gcd(z,n.BANS)!=1:
                        continue
                    legal.add(str(h))
                    m=n.P**n.value(z,n.P)*n.S**n.value(z,n.S)
                    w=forest(branches.get(str(h),[]),z,depth+1) if branches.get(str(h)) else Fraction(1)
                    candidates.append(Fraction(r**(20*h),m**39)*w)
                if not branches.keys()<=legal:
                    raise ValueError('owner branches outside finite legal head')
                row=min(candidates)
            if row < 1:
                raise ValueError('this owner needs generic loss-bank treatment')
            result*=row
        return result

    return forest(owner_tree,n.sig(q),0)


def previous(qualified):
    prior=baseline.prior_pairs(qualified=qualified)
    raw=baseline.SECOND.read_bytes()
    if sha256(raw).hexdigest()!=SECOND_SHA256:
        raise ValueError('prior deeper forest digest mismatch')
    rows=baseline.data(baseline.SECOND)
    current=set(map(int,rows))
    if len(current)!=144 or not current<=qualified.keys() or current & prior:
        raise ValueError('prior deeper forest coverage mismatch')
    return prior|current


def replay(path=FILE):
    if not __debug__:
        raise ValueError('inherited price assertions required')
    scope=n.scope()
    prior=previous(scope)
    hits=Counter()
    for key,tree in baseline.data(path).items():
        q=int(key)
        if key!=str(q) or q not in scope or q in prior:
            raise ValueError(f'unqualified or earlier pair: {q}')
        if not n.passes(q,scope[q],replay_row(q,tree)):
            raise ValueError(f'non-strict near-origin price for {q}')
        hits[scope[q]]+=1
    return {'new':sum(hits.values()),'remaining':len(scope)-len(prior)-sum(hits.values()),
            'byReturn':{f'{i},{j}':k for (i,j),k in sorted(hits.items())}}


if __name__=='__main__':
    print(json.dumps(replay(Path(sys.argv[1]) if len(sys.argv)>1 else FILE),sort_keys=True))
