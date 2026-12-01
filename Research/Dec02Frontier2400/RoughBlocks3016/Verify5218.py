#!/usr/bin/env python3
"""Replay 42,10,52#18, with separate inside/outside-forest Euler cases."""
import argparse
import json
from math import gcd, isqrt, prod
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise SystemExit('Proof verification requires assertions; do not run with -O')
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
REPO_MARKER = 'Research/GeminiMorning2400/Key7x12/Verify7x12.py'
REPO_HINT = Path('run_overnight/20261201T045645Z/repo')
REPO_CANDIDATES = list(HERE.parents) + [p/REPO_HINT for p in HERE.parents]
DEFAULT_REPO = next((p for p in REPO_CANDIDATES if (p/REPO_MARKER).is_file()),None)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, default=DEFAULT_REPO, help='frozen PerfectNumbers checkout root')
    ap.add_argument('--rough', type=Path, default=HERE/'Rough', help='compiled segmented scanner; relative to cwd or absolute')
    ap.add_argument('--independent-rough', type=Path, help='also run the complete non-sieving scanner')
    ap.add_argument('--workers', type=int, choices=range(1,9), default=5)
    ap.add_argument('--independent-seconds', type=int, default=300)
    args=ap.parse_args()
    if args.repo is None or not (args.repo/REPO_MARKER).is_file():
        ap.error('--repo must point at a PerfectNumbers checkout containing the frozen verifier')
    certs=args.repo.resolve()/'Research/GeminiMorning2400/Key7x12/Certs'
    sys.path.insert(0,str(certs.parent)); import Verify7x12 as v
    B=10**2400; parent='42,10,52'; P=1050148826719336195721; A=16148168401
    table=json.loads((certs.parent/'Residual4.json').read_bytes())
    assert table['remaining'][parent]=={'pivot':P,'exponents':[2,16,18]}
    rows=v.space()[parent] + [(P,18)]
    assert rows==[(7,12),(A,42),(173,10),(3,52),(P,18)]
    bank=json.loads((certs/'PrimeBank7x12.json').read_bytes())
    prim=v.IndepPrimes(bank['ecpp'],bank['pocklington'],v.K712.prime_checker())
    assert all(f%2==0 and prim.prime(q) for q,f in rows) and len(dict(rows))==len(rows)
    cert=json.loads((HERE/'Forest5218.json').read_bytes())
    absent=tuple(cert['absent']); assert cert['tag']==parent+'#18' and absent==(5,11,13)
    v.assert_abundancy_ban712(rows,absent)
    s=v.IndepState(rows,absent=absent); t=v.C.State(rows,absent=absent)
    assert not s.conflict and not t.conflict and s.D==t.D and s.base==t.base
    r=list(map(int,cert['roots'])); e=[tuple(map(int,x)) for x in cert['owners']]; head=cert['head']
    assert v.validate_shape_indep(s,r,e,head) and all(prim.prime(q) for q in r+list(dict(e)))
    v.C.validate_forest(t,r,e,head,prim.prime)
    trace={}; L=v.forest_lower_indep(s,r,dict(e),head,record=trace)
    forest=v.C.Forest(t,r,e,head)
    assert L==forest.lower()[0]==int(cert['bound']) and 10**2359<=L<10**2360
    L0=trace['base']*prod(trace['nodes'][q,h,0] for q,h in trace['c'].items())
    assert L0==forest.base*prod(forest.node(q,h,0) for q,h in forest.c.items())
    assert L0>B and 10**2444<=L0<10**2445
    # A pure parity relaxation; no assertion that an unpriced residual contains a tree Euler prime.
    xs=[]; R=80000000000
    for a,d,c,count in [(A,43,7439,79167829),(P,19,95975126171,184721104)]:
        sigma=v.sigma(a,d-1); assert sigma%c==0 and v.is_prime64(d)
        z=sigma//c; assert z>1 and isqrt(z)**2!=z and gcd(z,2*d)==1
        xs.append(z)
        cmd=[str(a),str(d),str(c),str(R)]
        out=subprocess.run([str(args.rough.resolve())]+cmd+['180'],capture_output=True,text=True,check=True,timeout=185).stdout.strip()
        K=(R-1)//(2*d)
        assert out==f'ROUGH base={a} d={d} den={c} R={R} K={K} primes={count}',out
        print(out,flush=True)
        if args.independent_rough:
            out=subprocess.run([str(args.independent_rough.resolve())]+cmd+[str(args.independent_seconds),str(args.workers)],capture_output=True,text=True,check=True,timeout=args.independent_seconds+5).stdout.strip()
            assert out==f'INDEPENDENT_ROUGH base={a} d={d} den={c} R={R} scanned={K}',out
            print(out,flush=True)
    q=3747607031112307667
    assert v.is_prime64(q) and v.sigma(3,52)==2586083*q
    xs.append(q); U=prod(xs)
    assert all(gcd(x,y)==1 for i,x in enumerate(xs) for y in xs[i+1:])
    assert s.D==U*prod(r) and trace['base']==s.X*U and trace['U']%U==0
    assert gcd(U,s.X*prod(r)*prod(dict(e)))==1 and L%U==0 and gcd(L//U,U)==1
    assert L*q*(R+1)**2>B
    print(f'CLOSED 42,10,52#18: outside forest L0 floor=2444; inside forest L floor=2359 times q*(R+1)^2 > B, q={q}, R={R}; only this exact cell is claimed',flush=True)


if __name__=='__main__':
    main()
