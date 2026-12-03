"""Greedy discovery for deeper distinct-owner fifth-power forests."""
import argparse
from fractions import Fraction
from functools import cache
import gzip
import json
from math import gcd,prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from DiscoverNearOrigin31 import candidate_factors,priceable
import NearOriginForest as f


@cache
def allowed(r):
    return r>2 and not f.banned_or_base(r) and priceable(r) is not None


def focus(q,coords,maxdepth):
    used={q}

    def take(rs):
        choices=sorted(r for r in set(rs)-used if allowed(r))
        used.update(choices)
        return [[r,[]] for r in choices]

    roots=take(r for z in (q+1,q*q+q+1,q*q-q+1) for r in candidate_factors(z))
    if not roots:
        return None

    def cost(nodes):
        return prod((f.row_price(r,cost(children) if children else Fraction(1)) for r,children in nodes),start=Fraction(1))

    def frontier(nodes,depth):
        for r,children in nodes:
            if not children:
                yield r,children,depth
            elif depth<maxdepth:
                tail=priceable(r,4)
                if tail is not None and f.row_price(r,cost(children)) < tail:
                    yield from frontier(children,depth+1)

    if f.n.passes(q,coords,cost(roots)):
        return roots
    dead=set()
    while True:
        nodes=sorted(frontier(roots,0), key=lambda x:x[0],reverse=True)
        progressed=False
        for r,children,d in nodes:
            if r in dead or d>=maxdepth or gcd(r*r+r+1,f.n.BANS)!=1 or priceable(r,4) is None:
                continue
            options=take(candidate_factors(r*r+r+1))
            if not options:
                dead.add(r)
                continue
            children.extend(options)
            progressed=True
            if f.n.passes(q,coords,cost(roots)):
                return roots
        if not progressed:
            return None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--depth',type=int,default=6,choices=range(2,9))
    args=parser.parse_args()
    prior=f.prior_pairs()
    opens=[(q,cs) for q,cs in f.n.scope().items() if q not in prior]
    cert={}
    for index,(q,cs) in enumerate(opens,1):
        result=focus(q,cs,args.depth)
        if result:
            cert[str(q)]=result
        if index%100==0:
            print(f'{index}/{len(opens)} {len(cert)}',flush=True)
    raw=json.dumps(cert,separators=(',',':')).encode('ascii')+b'\n'
    args.out.write_bytes(gzip.compress(raw,mtime=0) if args.out.suffix=='.gz' else raw)
    print(f.replay(args.out))


if __name__=='__main__':
    main()
