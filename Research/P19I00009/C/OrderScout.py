"""Discover/certify mandatory receiver demands with no affordable ordinary source."""
from functools import cache
from math import gcd
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Profile import R, A, T, S, LIVE, primes
sys.path.insert(0, str(A / 'Root1930' / 'LeadCells'))
from PairedPrice import lift, root
from OwnerReserve import owner_registry

@cache
def unramified_no_ordinary(q, budget):
    if q <= budget.bit_length() + 1:
        return False
    for d in range(3, budget.bit_length()+2, 2):
        if (q-1) % d:
            continue
        upper = root(budget,d-1)
        if upper >= q:
            return False
        if any(a + (0 if a % 2 else q) <= upper for a in lift(q,d,1)):
            return False
    return True

def scan(h, candidates, reg):
    x = 19**30 * T**18 * S**h
    z = T * R.C.sigma(T,18) * R.C.sigma(S,h)
    d = (z//gcd(z,2)) // gcd(z//gcd(z,2),x)
    # For unknown p, p^e <= B/(X D) * gcd(p^e,D).  The p^e <= B/X
    # relaxation is valid for every unnamed source, including named mandatory bases.
    impossible = []
    for q in sorted(set(candidates)|{T,S}):
        known = {T:18, S:h}.get(q)
        req = (known-R.C.valuation(z,q)) if known is not None else (R.C.valuation(d,q)%2)
        if req <= 0 or not reg(q):
            continue
        if unramified_no_ordinary(q,R.B//x):
            impossible.append([q, req])
    return impossible

if __name__ == '__main__':
    assert __debug__
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hints',type=Path)
    p.add_argument('--rows',type=Path,action='append',default=[])
    p.add_argument('--registry',type=Path,action='append',default=[])
    args=p.parse_args()
    regs=[R.load_registry(r) for r in args.registry]
    reg=lambda q:owner_registry()(q) or any(r(q) for r in regs)
    cand=set(primes(10000))
    for path in args.rows:
        cand.update(map(int,json.loads(path.read_bytes())))
    for h in LIVE:
        hints=set(map(int,(args.hints/f'F18_{h}.hints').read_text().split())) if args.hints else set()
        print(h,scan(h,cand|hints,reg),flush=True)
