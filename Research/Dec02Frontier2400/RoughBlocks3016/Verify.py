#!/usr/bin/env python3
"""Offline exact replay of the 42,10,30#16 certificate plus roughness sieve.

Run without -O and with a GNU C++17/GMP toolchain on a Unix system
(Windows: run both compiler and verifier in WSL). No discovery dependencies.
"""
import argparse
import hashlib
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
    ap.add_argument('--rough', type=Path, default=HERE / 'Rough', help='compiled segmented scanner; relative to cwd or absolute')
    ap.add_argument('--independent-rough', type=Path, help='optionally run the second complete scan')
    ap.add_argument('--workers', type=int, choices=range(1,9), default=5, help='independent scan worker count')
    ap.add_argument('--independent-seconds', type=int, default=300, help='deadline per independent scan')
    args = ap.parse_args()
    if args.repo is None or not (args.repo/REPO_MARKER).is_file():
        ap.error('--repo must point at a PerfectNumbers checkout containing the frozen verifier')
    root = args.repo.resolve(); certs = root / 'Research/GeminiMorning2400/Key7x12/Certs'
    sys.path.insert(0, str(certs.parent)); import Verify7x12 as v
    B = 10**2400; parent = '42,10,30'; h = 16; P = 1050148826719336195721
    table = json.loads((certs.parent / 'Residual4.json').read_bytes())
    assert table['remaining'][parent] == {'pivot': P, 'exponents': [16,18]}
    base = v.space()[parent]
    assert base == [(7,12), (16148168401,42), (173,10), (3,30)]
    rows = base + [(P,h)]
    prime_bank = json.loads((certs / 'PrimeBank7x12.json').read_bytes())
    prim = v.IndepPrimes(prime_bank['ecpp'], prime_bank['pocklington'], v.K712.prime_checker())
    new = json.loads((HERE / 'PrimeCertificates.json').read_bytes())
    # Strict standalone Pocklington check for the two >2^64 new forest factors.
    # Both certificates terminate immediately in deterministic 64-bit MR.
    for n in (32042863103038580179949, 3293400736455548013842390924704034762158610050647757):
        rec = new[str(n)]; ff = [(int(q),int(e)) for q,e in rec['factors']];
        assert all(e >= 1 and v.is_prime64(q) for q,e in ff) and len(dict(ff)) == len(ff)
        F = prod(q**e for q,e in ff)
        assert (n-1) % F == 0 and F**2 > n
        for q,_ in ff:
            a = int(rec['witness'][str(q)])
            assert 1 < a < n and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
        prim.ok.add(n)
    assert len(dict(rows)) == len(rows) and all(prim.prime(p) for p,_ in rows)
    cert = json.loads((HERE / 'Forest16.json').read_bytes())
    assert cert['tag'] == parent+'#16'
    absent = tuple(cert['absent']); assert absent == (5,11,13)
    v.assert_abundancy_ban712(rows,absent)
    rr = list(map(int,cert['roots'])); ee = [tuple(map(int,e)) for e in cert['owners']]; head = cert['head']
    s = v.IndepState(rows,absent=absent); t = v.C.State(rows,absent=absent)
    assert not s.conflict and not t.conflict and s.D == t.D and s.base == t.base
    assert v.validate_shape_indep(s, rr, ee, head)
    assert all(prim.prime(q) for q in rr+list(dict(ee)))
    v.C.validate_forest(t,rr,ee,head,prim.prime)
    trace = {}; L = v.forest_lower_indep(s,rr,dict(ee),head,record=trace)
    assert L == int(cert['bound']) == v.C.Forest(t,rr,ee,head).lower()[0]
    assert len(str(L))-1 == cert['floor'] == 2389
    specs = [(16148168401,43,7439),(P,17,1)]
    u = []
    for a,d,c in specs:
        assert d in (17,43) and v.is_prime64(d)
        z = v.sigma(a,d-1); assert z % c == 0; u.append(z//c)
    x,y = u; U = x*y
    assert x>1 and y>1 and gcd(x,y)==1
    assert isqrt(x)**2 != x and isqrt(y)**2 != y
    assert s.D == U*prod(rr) and trace['base'] == s.X*U and trace['U'] % U == 0
    assert gcd(U, s.X*prod(rr)*prod(dict(ee))) == 1
    assert L % U == 0 and gcd(L//U,U)==1
    R = B//L; assert R == 34894973940 and (R+1)*L>B
    print(f'FLOOR {cert["floor"]} roots={len(rr)} edges={len(ee)} R={R}',flush=True)
    for (a,d,c),z in zip(specs,u):
        assert gcd(z,2*d) == 1
        # subprocess failure, non-completion, or any hit must reject, never merely warn.
        cmd = [str(args.rough.resolve()),str(a),str(d),str(c),str(R),'180']
        run = subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=185)
        expected_count = {43:35767957,17:93892229}[d]
        assert run.stdout.strip() == f'ROUGH base={a} d={d} den={c} R={R} K={(R-1)//(2*d)} primes={expected_count}',run.stdout
        print(run.stdout.strip(),flush=True)
        if args.independent_rough:
            cmd = [str(args.independent_rough.resolve()),str(a),str(d),str(c),str(R),str(args.independent_seconds),str(args.workers)]
            run = subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=args.independent_seconds+5)
            assert run.stdout.strip() == f'INDEPENDENT_ROUGH base={a} d={d} den={c} R={R} scanned={(R-1)//(2*d)}',run.stdout
            print(run.stdout.strip(),flush=True)
    print('CLOSED 42,10,30#16: at least one disjoint nonsquare block is outside the unique Euler prime; its even-support valuation lift contributes a prime > R.',flush=True)
    # This is a bundled baseline dependency, not a second new cell.
    target='7x12:42,10,30#18'
    raw = (HERE / 'Forest18Baseline.json').read_bytes()
    assert hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest()=='299c804f1616dda78c90984a96432ad3abd8f0c87714735857a5d7182ef4d715'
    sibling=json.loads(raw)
    assert sibling['id']==target and sibling['closed']
    lb,_=v.verify_dual_forest(prim,base+[(P,18)],list(map(int,sibling['roots'])),[tuple(map(int,e)) for e in sibling['owners']],64,absent,target)
    assert lb==sibling['floor']
    print(f'REPLAYED baseline #18 floor={lb}; all Residual4 exponents [16,18] excluded; parent {parent} closed',flush=True)


if __name__ == '__main__':
    main()
