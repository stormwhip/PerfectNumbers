"""Replay complete double-positive windows at individually proved strict Euler caps."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
H=HERE.parents[1]/'Dec02Frontier2400'
sys.path[:0]=[str(H),str(HERE)]
from VerifyNarrowWideGrid import check, P, S, MIN

Q=10**578
BEFORE=10**583-1
BANDS=((300_000_000,1_000_000_000,13),(1_000_000_000,3_000_000_000,18),
       (3_000_000_000,10_000_000_000,18),(10_000_000_000,30_000_000_000,16),
       (30_000_000_000,100_000_000_000,19),(100_000_000_000,300_000_000_000,18),
       (300_000_000_000,1_000_000_000_000,19),(1_000_000_000_000,3_000_000_000_000,16),
       (3_000_000_000_000,10_000_000_000_000,18),(10_000_000_000_000,30_000_000_000_000,16),
       (30_000_000_000_000,100_000_000_000_000,19),(100_000_000_000_000,300_000_000_000_000,19),
       (300_000_000_000_000,1_000_000_000_000_000,19),(1_000_000_000_000_000,3_000_000_000_000_000,16),
       (3_000_000_000_000_000,10_000_000_000_000_000,19),(10_000_000_000_000_000,30_000_000_000_000_000,19))
EXPONENTS=(578,578,578,578,577,577,576,576,575,575,574,573,573,573,572,572)
FACTORS=(1,)*10+(5,1,1,1,1,1)
PREVIOUS=[H/'Wider583Coverage.json',H/'NarrowWideGrid31.json',*(H/f'NarrowWideGrid31{s}.json' for s in ('Third','Fourth','Fifth','Sixth','Seventh','Eighth'))]


def prior():
    old=set(); pins={}
    for p, n in zip(PREVIOUS,(66,30,21,10,9,15,9,6),strict=True):
        raw=p.read_bytes().replace(b'\r\n',b'\n')
        rows=json.loads(raw)['rows']
        found={tuple(r['ij']) for r in rows if r['status']=='excluded'}
        if len(rows)!=n or len(found)!=n or old&found:
            raise ValueError(f'invalid historical domain: {p.name}')
        old.update(found)
        pins[p.name]=sha256(raw).hexdigest()
    return old,pins


def census(lo,hi,Q=Q):
    return [(i,j) for i in range(1,269) for j in range(1,102)
            if (m:=P**i*S**j) and MIN<=2*m-1 and
            (4*lo+2)*m-1<=BEFORE<(4*hi+2)*m-1 and
            (4*4001+2)*m-1<=Q-1]


def main():
    if not __debug__:raise SystemExit('Assertions required')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scanner',type=Path,help='optional source-built GMP full modular prefilter')
    ap.add_argument('--workers',type=int,choices=range(1,13),default=3)
    ap.add_argument('--record',type=Path)
    ap.add_argument('--band',choices=range(1,len(BANDS)+1),type=int,default=1)
    a=ap.parse_args()
    old,pins=prior(); lo,hi,count=BANDS[a.band-1]
    e=EXPONENTS[a.band-1]; f=FACTORS[a.band-1]; Q=f*10**e
    checker=check
    if a.band>=11:
        from OrderProof import check as checker
    c=census(lo,hi,Q)
    if len(c)!=count or set(c)&old:raise ValueError('historical overlap or wrong exact domain')
    scanner=str(a.scanner.resolve(strict=True)) if a.scanner else None
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=[]
        for row in pool.map(partial(checker,binary=scanner,Q=Q),c):
            rows.append(row)
            print(row,flush=True)
    report=dict(factor=f,exponent=e,historicalHalfIndex=[lo,hi],historicalNormalizedHashes=pins,
                rows=rows)
    if a.record:
        with a.record.open('x',encoding='utf-8',newline='\n') as fp:
            json.dump(report,fp,indent=2,sort_keys=True);fp.write('\n')
    elif report!=json.loads((HERE/f'Band{a.band}.json').read_bytes()):
        raise ValueError('cold arithmetic or historical pins differ')
    print('PASS',len(rows),'entire double-positive coordinate windows in band',a.band,flush=True)


if __name__=='__main__':main()
