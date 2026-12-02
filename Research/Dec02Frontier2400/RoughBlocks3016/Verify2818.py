#!/usr/bin/env python3
"""Deterministically exclude only exact cell 42,10,28#18."""
from argparse import ArgumentParser
from math import gcd, isqrt, prod
from pathlib import Path
import json, subprocess, sys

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
    ap.add_argument('--rough',type=Path,default=HERE/'Rough')
    ap.add_argument('--independent-rough',type=Path)
    ap.add_argument('--workers',type=int,choices=range(1,9),default=5)
    ap.add_argument('--independent-seconds',type=int,default=300)
    args=ap.parse_args()
    if args.repo is None or not (args.repo/MARK).is_file():ap.error('--repo must select the frozen repository checkout')
    module=(args.repo/MARK).resolve(); certs=module.parent/'Certs'
    sys.path.insert(0,str(module.parent)); import Verify7x12 as v
    B=10**2400; A=16148168401; P=1050148826719336195721; parent='42,10,28'
    table=json.loads((module.parent/'Residual4.json').read_bytes())['remaining']
    assert table[parent]=={'pivot':P,'exponents':[2,16,18]}
    rows=v.space()[parent]+[(P,18)]
    assert rows==[(7,12),(A,42),(173,10),(3,28),(P,18)]
    bank=json.loads((certs/'PrimeBank7x12.json').read_bytes()); prim=v.IndepPrimes(bank['ecpp'],bank['pocklington'],v.K712.prime_checker())
    assert all(prim.prime(q) and f%2==0 for q,f in rows) and len(dict(rows))==len(rows)
    cert=json.loads((HERE/'Forest2818.json').read_bytes()); assert cert['tag']==parent+'#18'
    ab=tuple(cert['absent']); assert ab==(5,11,13); v.assert_abundancy_ban712(rows,ab)
    s=v.IndepState(rows,absent=ab); t=v.C.State(rows,absent=ab)
    assert not s.conflict and not t.conflict and s.D==t.D and s.base==t.base
    r=cert['roots']; e=cert['owners']; h=cert['head']
    assert v.validate_shape_indep(s,r,e,h) and all(prim.prime(q) for q in r+list(dict(e)))
    v.C.validate_forest(t,r,e,h,prim.prime)
    trace={}; L=v.forest_lower_indep(s,r,dict(e),h,record=trace); f=v.C.Forest(t,r,e,h)
    assert L==f.lower()[0]==int(cert['bound']) and 10**2387<=L<10**2388
    L0=trace['base']*prod(trace['nodes'][q,vv,0] for q,vv in trace['c'].items())
    assert L0==f.base*prod(f.node(q,vv,0) for q,vv in f.c.items()) and 10**2454<=L0<10**2455 and L0>B
    xs=[]; multipliers=[]
    for a,d,c,R,count in [(A,43,7439,34894973940,35767957),(P,19,95975126171,80000000000,184721104)]:
        x=v.sigma(a,d-1); assert x%c==0 and v.is_prime64(d); x//=c
        assert x>1 and isqrt(x)**2!=x and gcd(x,2*d)==1
        xs.append(x);multipliers.append(R+1)
        common=[str(a),str(d),str(c),str(R)]; k=(R-1)//(2*d)
        completed=subprocess.run([str(args.rough.resolve())]+common+['180'],capture_output=True,text=True,check=True,timeout=185)
        assert completed.stdout.strip()==f'ROUGH base={a} d={d} den={c} R={R} K={k} primes={count}'
        print(completed.stdout.strip(),flush=True)
        if args.independent_rough:
            completed=subprocess.run([str(args.independent_rough.resolve())]+common+[str(args.independent_seconds),str(args.workers)],capture_output=True,text=True,check=True,timeout=args.independent_seconds+5)
            assert completed.stdout.strip()==f'INDEPENDENT_ROUGH base={a} d={d} den={c} R={R} scanned={k}'
            print(completed.stdout.strip(),flush=True)
    x,y=xs; U=x*y
    assert gcd(x,y)==1 and s.D==U*prod(r) and trace['base']==s.X*U and trace['U']%U==0
    assert gcd(U,s.X*prod(r)*prod(dict(e)))==1 and L%U==0 and gcd(L//U,U)==1
    assert L*prod(multipliers)>B
    print('CLOSED 42,10,28#18: all-even-forest floor 2454; if Euler is inside forest, floor 2387 times two >R prime lifts exceeds B; exact cell only',flush=True)


if __name__=='__main__':main()
