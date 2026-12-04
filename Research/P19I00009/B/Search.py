"""Bounded exact owner search; output is evidence only after Check.py replay."""
import argparse
from functools import cache
import json
from math import prod
from pathlib import Path
import subprocess
from time import monotonic
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import R, E, O, BASE, registry, seed
from Linear import cost


def timed_cost(rows,ts,fact,extra,timeout):
    try:
        proc=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(Path(__file__).resolve()),
                             '--price-worker',json.dumps((list(rows.items()),ts,list(fact),list(map(str,extra))))],
                            capture_output=True,check=True,timeout=timeout)
    except subprocess.TimeoutExpired:
        return False
    return proc.stdout.strip()==b'PROVED'


def run(h, hints, maxdepth, node_cap, seconds, extra=(), start_price_depth=2, price_seconds=0):
    initial=seed(h)
    rg=registry(extra)
    O.owner_registry=lambda:rg
    warm=tuple(sorted(p for p in set(O.primes(3000))|set(hints)|set(BASE) if rg(p)))
    start=monotonic()
    nodes=0
    first_open=None
    @cache
    def options(p, items):
        return E.split(dict(items),p)
    def solve(rows,level):
        nonlocal nodes,first_open
        nodes+=1
        if nodes>node_cap or monotonic()-start>seconds:
            return ['open']
        X,out,D=E.state(rows)
        fact={p:R.C.valuation(D,p) for p in warm if D%p==0}
        odd=[p for p,c in fact.items() if c%2]
        has=any(e%2 for e in rows.values())
        eu=1 if has else max([1,*[p for p in odd if p%4==1]])
        if X*D*prod(odd)>R.B*eu:
            return ['odd',odd]
        cap=R.B//X
        targets=tuple(p for p,e in rows.items() if p>cap.bit_length()+1 and e>R.C.valuation(out,p))
        ordered=sorted(targets,key=lambda p:p**(rows[p]-R.C.valuation(out,p)),reverse=True)
        if level>=start_price_depth:
            for ts in [tuple(ordered[:n]) for n in range(min(3,len(ordered)),0,-1)]:
                if price_seconds:
                    remaining=seconds-(monotonic()-start)
                    if remaining<=0:
                        return ['open']
                    strict=timed_cost(rows,ts,fact,extra,min(remaining,price_seconds))
                else:
                    z=cost(rows,ts,fact)
                    strict=z is not None and min(z[:2])>R.B
                if strict:
                    return ['cost',list(ts),list(fact)]
        if level<maxdepth and fact:
            items=tuple(rows.items())
            # Prefer a fully forced owner with a short exact spectrum, unless a
            # common top-level owner gives a controlled comparison to h=80/82.
            p=BASE[1] if level==0 and BASE[1] in fact else BASE[0] if level==1 and BASE[0] in fact else min(fact, key=lambda p:(len(options(p,items)),-p))
            es=options(p,items)
            kids={}
            # High heights generally leave less headroom and are the cheap
            # terminals. Search them first; the checked cover is unchanged.
            for e in reversed(es):
                kids[str(e)]=solve({**rows,p:e},level+1)
                if kids[str(e)]==['open'] and (nodes>node_cap or monotonic()-start>seconds):
                    kids.update((str(k),['open']) for k in es if str(k) not in kids)
                    break
            return ['split',p,kids]
        if first_open is None:
            first_open=list(rows.items())
            print(json.dumps({'first_open':first_open,'h':h,'X_times_D_floor':len(str(X*D))-1,'gaps':[(p,rows[p]-R.C.valuation(out,p)) for p in targets], 'owners':list(fact.items())}),flush=True)
        return ['open']
    tree=solve(initial,0)
    def count(t):
        if t[0]!='split':return (1,0) if t[0]=='open' else (0,1)
        x=[count(k) for k in t[2].values()];return sum(a for a,b in x),sum(b for a,b in x)
    a,b=count(tree)
    print(json.dumps({'h':h,'searched_nodes':nodes,'open':a,'closed_terminals':b,'first_open':first_open}),flush=True)
    return tree

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--price-worker':
        row,ts,hs,extra=json.loads(sys.argv[2])
        rg=registry(tuple(map(Path,extra)))
        O.owner_registry=lambda:rg
        z=cost(dict(row),tuple(ts),hs)
        print('PROVED' if z is not None and min(z[:2])>R.B else 'OPEN')
        raise SystemExit(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('h',type=int)
    parser.add_argument('--hints',type=Path,action='append',default=[])
    parser.add_argument('--registry',type=Path,action='append',default=[])
    parser.add_argument('--depth',type=int,default=3)
    parser.add_argument('--nodes',type=int,default=1000)
    parser.add_argument('--seconds',type=int,default=90)
    parser.add_argument('--price-seconds',type=float,default=0,help='hard deadline per pricing attempt (0: in-process caching)')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    hints=set()
    for p in args.hints:
        raw=p.read_text()
        hints.update(int(n) for n in (json.loads(raw) if p.suffix=='.json' else raw.split()) if str(n).isdecimal())
    if args.price_seconds<0:
        parser.error('--price-seconds must be nonnegative')
    tree=run(args.h,hints,args.depth,args.nodes,args.seconds,tuple(args.registry),price_seconds=args.price_seconds)
    args.output.write_text(json.dumps({'h':args.h,'tree':tree},separators=(',',':'))+'\n',encoding='ascii')
