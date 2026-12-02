#!/usr/bin/env python3
"""Dual-engine deterministic replay of newly closed, exact-only (7,12) cells."""
from argparse import ArgumentParser
from math import gcd, prod
from pathlib import Path
import json
import sys

if not __debug__:
    raise SystemExit('Proof verification requires assertions; do not run with -O')
sys.set_int_max_str_digits(0)
HERE=Path(__file__).resolve().parent
MARK='Research/GeminiMorning2400/Key7x12/Verify7x12.py'
CANDIDATES=list(HERE.parents)+[x/'run_overnight/20261201T045645Z/repo' for x in HERE.parents]
DEFAULT_REPO=next((p for p in CANDIDATES if (p/MARK).is_file()),None)


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,default=DEFAULT_REPO)
    args=ap.parse_args()
    if args.repo is None or not (args.repo/MARK).is_file():ap.error('--repo must select the frozen repository checkout')
    module=(args.repo/MARK).resolve()
    sys.path.insert(0,str(module.parent)); import Verify7x12 as v
    b=json.loads((module.parent/'Certs/PrimeBank7x12.json').read_bytes()); extra=json.loads((HERE/'ForestBatchPrimeCertificates.json').read_bytes())
    prim=v.IndepPrimes(b['ecpp'],b['pocklington'],v.K712.prime_checker())
    # Independently validate each extra Pocklington entry with proper sub-primes, joint product divisibility and exact witnesses.
    for n in sorted(map(int,extra)):
        info=extra[str(n)]; fs=[tuple(map(int,x)) for x in info['factors']]
        assert len(fs)==len(dict(fs)) and all(1<q<n and a>=1 and prim.prime(q) for q,a in fs)
        F=prod(q**a for q,a in fs)
        assert F*F>n and (n-1)%F==0
        for q,_ in fs:
            a=int(info['witness'][str(q)])
            assert 1<a<n and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
        prim.ok.add(n)
    table=json.loads((module.parent/'Residual4.json').read_bytes())['remaining']; cells=v.space()
    expected={'42,2,42#16':(380808546861411923,[4,6,12,16,18],2441), '42,2,36#18':(17189128703,[6,10,12,16,18,22,28,30],2451)}
    certs=json.loads((HERE/'ForestBatch.json').read_bytes())
    assert set(certs)==set(expected)
    for tag,(pivot,domain,expected_floor) in expected.items():
        parent,h=tag.split('#'); h=int(h); c=certs[tag]
        assert c['tag']==tag and table[parent]=={'pivot':pivot,'exponents':domain} and h in domain
        rows=cells[parent]+[(pivot,h)]
        assert rows==[(7,12),(16148168401,42),(173,2),(3,int(parent.split(',')[-1])),(pivot,h)]
        assert all(prim.prime(q) for q,f in rows)
        ab=tuple(map(int,c['absent'])); assert ab==(5,)
        fl,_=v.verify_dual_forest(prim,rows,list(map(int,c['roots'])),[tuple(map(int,x)) for x in c['owners']],c['head'],ab,tag)
        assert fl==expected_floor==c['floor']
        frozen=v.C.Forest(v.C.State(rows,absent=ab),c['roots'],c['owners'],c['head']).lower()[0]
        assert frozen==int(c['bound'])>10**2400
        print(f'CLOSED {tag} exact ONLY, decimal floor {fl}, {len(c["roots"])} roots / {len(c["owners"])} edges',flush=True)


if __name__=='__main__':main()
