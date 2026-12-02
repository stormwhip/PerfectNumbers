"""Search finite-head repeated-output proofs for the remaining near band."""
from fractions import Fraction
import gzip
import json
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from DiscoverNearOrigin31 import candidate_factors
import NearOriginMultiplicity as m


def discover(q,coords):
    used={q}
    n=m.n

    def roots(rs,source):
        out=[]
        for r in sorted(set(rs)-used):
            if r<=2 or m.baseline.banned_or_base(r):
                continue
            try:
                m.root_min(r,n.value(source,r))
            except AssertionError:
                continue
            out.append([r,0,{}]); used.add(r)
        return out

    z=n.sig(q)
    tree=roots((r for w in (q+1,q*q+q+1,q*q-q+1) for r in candidate_factors(w)),z)
    if not tree:
        return None
    if n.passes(q,coords,m.replay_row(q,tree)):
        return tree
    todo=[(row,z,0) for row in tree]
    while todo:
        todo.sort(key=lambda u:u[0][0])
        node,src,depth=todo.pop()
        r,_,branches=node
        v=n.value(src,r)
        low=max(2,v+v%2)
        target=5 if depth==0 and r<500 else 2 if depth==0 else 1
        used_before=set(used)
        added=[]
        try:
            m.root_min(r,low+2*target)
        except AssertionError:
            continue
        for h in range(low,low+2*target,2):
            z=(r**(h+1)-1)//(r-1)
            if gcd(z,n.BANS)!=1:
                continue
            children=roots(candidate_factors(z),z)
            if children:
                branches[str(h)]=children
                added.extend((x,z,depth+1) for x in children)
        if not added:
            continue
        node[1]=target
        try:
            score=m.replay_row(q,tree)
        except ValueError:
            node[1]=0; branches.clear(); used.intersection_update(used_before)
            continue
        if n.passes(q,coords,score):
            return tree
        if depth<4:
            todo.extend(added)
    return None


def main(path):
    scope=m.n.scope()
    prior=m.previous(scope)
    out={}
    for ix,(q,coords) in enumerate(((q,c) for q,c in scope.items() if q not in prior),1):
        row=discover(q,coords)
        if row:
            out[str(q)]=row
        if ix%100==0:
            print(ix,len(out),flush=True)
    raw=json.dumps(out,separators=(',',':')).encode()+b'\n'
    path.write_bytes(gzip.compress(raw,mtime=0))
    print(m.replay(path))


if __name__=='__main__':
    main(Path(sys.argv[1]))
