"""Cold enumeration for an entire Euler-window band, never trust discovery row status."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from math import gcd
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = ROOT / 'Research/DualKeyBreakthrough2400/Theory'
sys.path.insert(0, str(FROZEN))
from OrderSlit import blocked, small, MIN, P, S


def replay(pair, exponent, use_gmp):
    i,j=pair
    if use_gmp:
        from gmpy2 import powmod
    else:
        powmod=pow
    Q=10**exponent-1
    m=P**i*S**j
    maximum=(Q+1)//(2*m)
    count=0
    for k in range(1,maximum+1,2):
        if gcd(k,7*11*19*P*S)>1:
            continue
        q=2*m*k-1
        if any(q%t==0 for t in small) or powmod(2,q-1,q)!=1:
            continue
        count+=1
        if not blocked(q):
            return dict(ij=[i,j],kmax=maximum,status='open',first_open_k=k,fermat_survivors=count)
    return dict(ij=[i,j],kmax=maximum,status='excluded',fermat_survivors=count)


def main():
    if not __debug__:
        raise SystemExit('Refuse optimized interpreter')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,choices=range(1,13),default=6)
    ap.add_argument('--exponent',type=int,default=583,choices=(583,584))
    ap.add_argument('--gmp',action='store_true',help='Use exact GMP modular exponentiation for the Fermat necessary condition')
    ap.add_argument('--record',type=Path)
    a=ap.parse_args()
    limit=350000
    cutoff=10**a.exponent-1
    cases=[]
    for i in range(269):
        for j in range(102):
            m=P**i*S**j
            lo=2*m-1
            if MIN<=lo<=cutoff and lo+4*m*4001<=cutoff<lo+4*m*limit:
                cases.append((i,j))
    print('Checking',len(cases),'complete independent coordinate windows',flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=[]
        for row in pool.map(partial(replay,exponent=a.exponent,use_gmp=a.gmp),cases):
            rows.append(row)
            print(row,flush=True)
    report=dict(exponent=a.exponent,k_half_limit=limit,old_limit=4001,rows=rows,
                excluded_positive=sum(r['status']=='excluded' and all(r['ij']) for r in rows))
    if a.record:
        with a.record.open('x',encoding='utf-8') as fp:
            json.dump(report,fp,indent=2,sort_keys=True);fp.write('\n')
    else:
        if report!=json.loads((HERE/f'Wider{a.exponent}Coverage.json').read_bytes()):
            raise ValueError('Exact window proof did not match published receipt')
    print('PASS exact wider band:',report['excluded_positive'],'additional double-positive closed windows',flush=True)


if __name__=='__main__':main()
