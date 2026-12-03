"""Discovery only: full 46-bit direct factorization, then bounded deeper forests."""
import argparse
from functools import cache
from math import gcd
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter

from Replay import H, R, n, residual, baseline, strict, old_cost
from sympy import factorint


@cache
def factors(x, budget):
    return tuple(sorted(int(p) for p in factorint(x,limit=budget or None)
                        if 2<int(p)<2**64 and n.prime(int(p))))


def direct_roots(q,hints):
    z = n.sig(q)
    return roots(hints or (p for x in (q+1,q*q+q+1,q*q-q+1) for p in factors(x,0)),z,{q})


def roots(candidates,source,used):
    out = []
    for r in sorted(set(candidates)-used):
        if r<3 or baseline.parent.baseline.banned_or_base(r) or source%r or not n.prime(r):
            continue
        try:
            baseline.parent.root_min(r,n.value(source,r))
        except AssertionError:
            continue
        out.append([r,0,{}])
        used.add(r)
    return out


def extend(q,coord,tree, head=4, depth_cap=3, budget=3000):
    used = {q} | {x[0] for x in tree}
    todo = [(v,n.sig(q),0) for v in tree]
    while todo:
        row,src,depth = max(todo,key=lambda t:(-t[2],t[0][0]))
        todo.remove((row,src,depth))
        r = row[0]
        v=n.value(src,r)
        low=max(2,v+v%2)
        target=head if r<500 else 2 if not depth else 1
        used0=set(used)
        more=[]
        try:
            baseline.parent.root_min(r,low+2*target)
        except AssertionError:
            continue
        branches={}
        for h in range(low,low+2*target,2):
            z=(r**(h+1)-1)//(r-1)
            if gcd(z,n.BANS)>1:
                continue
            rr=roots(factors(z,0 if z.bit_length()<=55 else budget),z,used)
            if rr:
                branches[str(h)]=rr
                more.extend((x,z,depth+1) for x in rr)
        if not more:
            continue
        row[1],row[2]=target,branches
        try:
            if strict(q,coord,tree):
                return tree
        except ValueError:
            row[1],row[2]=0,{}
            used.intersection_update(used0)
            continue
        if depth<depth_cap:
            todo.extend(more)
    return None


def run(hints, do_split, out):
    t=perf_counter(); scope=residual()
    if hints:
        raw=json.loads(hints.read_bytes()); known={int(k):v for k,v in raw.items()}
        if set(known)!=scope.keys():
            raise ValueError('hint key scope')
    else:
        known={}
    data={'direct':{},'split':{}}
    rest={}
    for q,coord in scope.items():
        rr=direct_roots(q,known.get(q))
        if strict(q,coord,rr):
            data['direct'][str(q)]=rr
        else:
            rest[q]=rr
    print('direct',len(data['direct']),'open',len(rest),'time',perf_counter()-t,flush=True)
    if do_split:
        for idx,(q,rr) in enumerate(rest.items(),1):
            hit=extend(q,scope[q],rr)
            if hit:
                data['split'][str(q)]=hit
            if idx%30==0:
                print('splits',idx,len(data['split']),perf_counter()-t,flush=True)
    path=out.with_suffix('.tmp')
    path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode()+b'\n',mtime=0))
    path.replace(out)
    print('written',out.name, len(data['direct']),len(data['split']),perf_counter()-t,flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--hints',type=Path)
    ap.add_argument('--only-direct',action='store_true')
    ap.add_argument('--out',type=Path,default=H/'Forest.json.gz')
    a=ap.parse_args(); run(a.hints,not a.only_direct,a.out)
