"""Reconstruct (19,32) first-fiber domain, optionally run/cold-check V22 search."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'Research/ProofTreeV22'))
from BigPrime import prime64
from Verify import verify_summary

P, E, Q = 19, 32, 7302593769703
EXTRAS = (3, 67, 127, 2113, 104281, 34451077, 62060021)
A = Q * prod(EXTRAS)
B = 10**2400


def sigma(r,h):
    return (r**(h+1)-1)//(r-1)


def domain():
    if not all(map(prime64,(P,Q,*EXTRAS))) or A!=sigma(P,E):
        raise ValueError('invalid exact pivot or factorization')
    f = 1
    live = []
    while P**E*(A//Q)*Q**f <= B:
        if f%2 == 0 or (Q%4==f%4==1):
            s = A*sigma(Q,f)
            x = P**E*Q**f
            if s%4==0:
                raise ValueError('Euler 2-adic consistency failed')
            d = s//(1+f%2)
            v_p = v_q = 0
            while d%P==0:
                d//=P
                v_p+=1
            while d%Q==0:
                d//=Q
                v_q+=1
            if s<=2*x and v_p<=E and v_q<=f and x*d<=B:
                live.append(f)
        f += 1
    return live, f


def seed(f):
    return f'V22SEED1\nbound 2400\nexact {P} {E}\nexact {Q} {f}\n'+''.join(f'present {p}\n' for p in EXTRAS)


def verify(files):
    live, t = domain()
    proofs = {}
    for p in files:
        f = int(p.stem)
        if f not in live or f in proofs or str(f)!=p.stem:
            raise ValueError('wrong or duplicate first fiber')
        raw = p.read_bytes().replace(b'\r\n',b'\n')
        result = verify_summary(seed(f),raw.decode('ascii'),collect_open=False)
        if not result.proved:
            raise ValueError(f'first {f} not proved')
        proofs[f] = dict(sha256=sha256(raw).hexdigest(),leaves=result.closed_leaves,ops=result.operators)
    return dict(key=[P,E],pivot=Q,mandatory=EXTRAS,rawTail=t,domain=live,excluded=sorted(proofs),
                residual=sorted(set(live)-proofs.keys()),proofs=proofs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--seconds',type=int,default=5)
    parser.add_argument('--nodes',type=int,default=36000)
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--limit',type=int,default=0)
    parser.add_argument('first',type=int,nargs='*')
    a=parser.parse_args()
    cold = verify(sorted((HERE/'Certificates').glob('*.tree')))
    if not a.engine:
        print(json.dumps(cold,indent=2,sort_keys=True))
        return
    if not a.out or not 1<=a.workers<=6 or not 1<=a.seconds<=120 or not 1<=a.nodes<=250000:
        parser.error('engine use requires an out directory and valid resource caps')
    engine=a.engine.resolve(strict=True)
    out=a.out.resolve()
    if out==HERE/'Certificates' or HERE/'Certificates' in out.parents:
        parser.error('cannot write into accepted certificate directory')
    out.mkdir(parents=True,exist_ok=True)
    first=a.first or sorted(cold['residual'],reverse=True)
    if len(first)!=len(set(first)) or not set(first)<=set(cold['residual']):
        parser.error('invalid first-fiber subset')
    if a.limit>0:
        first=first[:a.limit]

    def go(f):
        s,t=out/f'{f}.seed',out/f'{f}.tree'
        s.write_text(seed(f),encoding='ascii')
        start=monotonic()
        r=subprocess.run([str(engine),str(s),str(t),'--trial','45000','--road','5000','--nodes',str(a.nodes),
                          '--seconds',str(a.seconds),'--depth','21','--price','--forest','12','--blocks',
                          '--adaptive','--propagate','--lte-supply','--joint-lte','--lte-reserve-parity','--supply'],
                         cwd=ROOT,capture_output=True,text=True)
        if r.returncode not in (0,3):
            raise ValueError(f'{f}: {r.stderr}')
        check=verify_summary(seed(f),t.read_text(encoding='ascii'),collect_open=False)
        if check.proved != (r.returncode==0):
            raise ValueError(f'{f}: engine and cold verdict differ')
        return f,'PROVED' if check.proved else 'OPEN',check.closed_leaves,check.open_leaves,round(monotonic()-start,2)

    with ThreadPoolExecutor(a.workers) as x:
        for row in x.map(go,first):
            print(*row,flush=True)


if __name__=='__main__':
    main()
