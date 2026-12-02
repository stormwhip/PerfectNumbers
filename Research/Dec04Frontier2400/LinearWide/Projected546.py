"""Replay new bounded windows after composing the strict q<10^546 proof."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowerShort import FLOOR, LIMIT, P, S, need, preconditions
from OrderProof import check
from LowerBands import receipt

Q=10**546
PREVIOUS=10**550
EXTRA_550=(25000,80000,250000)
PINS={8003:'3799f7b91e50bb2d004df08eaecadb8ebb04ffa773a98e2a8712693c2d6c6ca7',
      250000:'bf44bac7b3efffe2f32b6843243508bf021d4991d3eca31fd3b67c872b10e550'}


def projected_receipt(hi):
    raw=(HERE/f'Projected546-{hi}.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==PINS[hi],'wrong projected packet')
    return json.loads(raw)


def coordinates():
    return {(i,j): P**i*S**j for i in range(1,269) for j in range(1,102)}


def prior_lower():
    old={tuple(ij) for ij in json.loads((HERE/'LowerShort550.json').read_bytes())['closed']}
    need(len(old)==157,'changed prior short domain')
    for k in EXTRA_550:
        packet=receipt(k)
        need(packet['strict_exp']==550 and packet['high']==k,'bad prior wide scope')
        xy={tuple(r['ij']) for r in packet['rows'] if r['status']=='excluded'}
        need(len(xy)==len(packet['rows']) and not old&xy,'bad prior wide cases')
        old|=xy
    need(len(old)==217,'bad prior lower union')
    return old


def domains():
    preconditions(Q)
    pairs=coordinates();old=prior_lower()
    before={ij for ij,m in pairs.items() if 2*m-1<PREVIOUS}
    curr={ij for ij,m in pairs.items() if 2*m-1<Q}
    need(old<=before and len(before)==22980 and len(curr)==22819,'size scope drift')
    need(before-curr<=old and len(curr&old)==56,'new cap is not entirely covered by prior certificates')
    return pairs,curr,old


def band(lo,hi,workers,binary):
    pairs,curr,old=domains()
    todo=sorted(ij for ij in curr-old if (m:=pairs[ij])*2-1>=FLOOR and lo<=Q//(2*m)<=hi)
    pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    with pool(max_workers=workers) as ex:
        rows=list(ex.map(partial(check,binary=binary,Q=Q),todo))
    return dict(exponent=546,min=lo,max=hi,rows=rows)


def union(maxima):
    pairs,curr,old=domains()
    prior=curr&old
    nxt=1; new=set()
    for hi in maxima:
        packet=projected_receipt(hi)
        todo=sorted(ij for ij in curr-old if (m:=pairs[ij])*2-1>=FLOOR and nxt<=Q//(2*m)<=hi)
        need((packet['exponent'],packet['min'],packet['max'])==(546,nxt,hi) and
             [tuple(r['ij']) for r in packet['rows']]==todo,'changed projected band census')
        for ij,r in zip(todo,packet['rows'],strict=True):
            need(r['kmax']==Q//(2*pairs[ij]) and r['status']=='excluded' and ij not in new,'bad projected band row')
            new.add(ij)
        nxt=hi+1
    return dict(cap=546,direct_remaining=len(curr),inherited_lower=len(prior),new=len(new),remaining=len(curr-prior-new))


def main():
    need(__debug__,'Assert enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--through',default=LIMIT,type=int,choices=(LIMIT,250000))
    p.add_argument('--workers',default=3,type=int,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--union-only',action='store_true')
    a=p.parse_args()
    binary=None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True))
    maxima=(LIMIT,) if a.through==LIMIT else (LIMIT,250000)
    if not a.union_only:
        lo=1
        for hi in maxima:
            data=band(lo,hi,a.workers,binary)
            need(data==projected_receipt(hi),'projected band replay mismatch')
            print('PASS',hi,len(data['rows']),sum(row['fermat_survivors'] for row in data['rows']),flush=True)
            lo=hi+1
    print(json.dumps(union(maxima),sort_keys=True))


if __name__=='__main__':
    main()
