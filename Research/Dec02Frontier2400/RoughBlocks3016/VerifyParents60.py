#!/usr/bin/env python3
"""Replay both singleton whole parents 42,2,60 and 42,10,60."""
from argparse import ArgumentParser
from math import gcd,prod
from pathlib import Path
import json,sys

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
    mod=(args.repo/MARK).resolve(); sys.path.insert(0,str(mod.parent)); import Verify7x12 as v
    B=10**2400; P=105293313660391861035901; A=16148168401
    table=json.loads((mod.parent/'Residual4.json').read_bytes())['remaining']; cells=v.space()
    bank=json.loads((mod.parent/'Certs/PrimeBank7x12.json').read_bytes()); extra=json.loads((HERE/'Parents60.json').read_bytes())
    prim=v.IndepPrimes(bank['ecpp']|extra['ecpp'],bank['pocklington'],v.K712.prime_checker())
    for n in sorted(map(int,extra['pocklington'])):
        info=extra['pocklington'][str(n)]; fs=[tuple(map(int,x)) for x in info['factors']]
        assert len(fs)==len(dict(fs)) and all(1<q<n and k>=1 and prim.prime(q) for q,k in fs)
        F=prod(q**k for q,k in fs); assert F*F>n and (n-1)%F==0
        for q,_ in fs:
            a=int(info['witness'][str(q)])
            assert 1<a<n and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
        prim.ok.add(n)
    new_roots=(718901021320819,4410884419161208787,64663566214386726581)
    assert all(prim.prime(q) for q in new_roots) and v.sigma(P,6)%prod(new_roots)==0
    assert set(extra['forests'])=={'42,2,60#6','42,10,60#6'}
    for e173,ab,expected in [(2,(5,),2448),(10,(5,11,13),2530)]:
        parent=f'42,{e173},60'; tag=parent+'#6'
        assert table[parent]=={'pivot':P,'exponents':[6]}
        rows=cells[parent]+[(P,6)]; assert rows==[(7,12),(A,42),(173,e173),(3,60),(P,6)]
        assert all(prim.prime(q) and f%2==0 for q,f in rows)
        cert=extra['forests'][tag]; assert cert['tag']==tag and tuple(cert['absent'])==ab
        r=cert['roots']; ee=[tuple(x) for x in cert['owners']]; head=cert['head']
        assert all(q in r for q in new_roots)
        floor,_=v.verify_dual_forest(prim,rows,r,ee,head,ab,tag)
        L=v.C.Forest(v.C.State(rows,absent=ab),r,ee,head).lower()[0]
        assert L==int(cert['bound'])>B and floor==cert['floor']==expected
        print(f'CLOSED {tag}: same exact lower bound by two engines, floor {expected}, {len(r)} roots / {len(ee)} edges; no surviving exact sibling, whole parent {parent} closed',flush=True)


if __name__=='__main__':main()
