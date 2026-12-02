"""Discovery-only donor/factoring hint extraction for the V22 search."""
from pathlib import Path
from collections import defaultdict
import argparse
import gzip
import json
import sys
from functools import cache
from math import prod
from hashlib import sha256

from Prepare import HERE, R, C, Q19
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/Overnight1116'), str(R / 'ProofTreeV22')]
from DiscoverForests import Bank
from BigPrime import load_registry
import Verify
from sympy import cyclotomic_poly, factorint, isprime, divisors


@cache
def load_bank():
    return Bank()


def data(path):
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_bytes())


def donors():
    adj = defaultdict(set)
    ecpp = {}
    labels = set()
    def lab(z):
        if isinstance(z, str) and z.isdecimal() and len(z) <= 500:
            z = int(z)
        return z if type(z) == int and z > 2 and z & 1 else None
    def visit(node):
        if type(node) == list:
            for x in node:
                if isinstance(x, (dict, list)):
                    visit(x)
        elif type(node) == dict:
            for k, value in node.items():
                if k in ('roots',) and type(value) == list:
                    labels.update(q for q in map(lab, value) if q)
                elif k in ('owners', 'edges', 'base_edges') and type(value) == list:
                    for pair in value:
                        if type(pair) == list and len(pair) == 2:
                            a, b = map(lab, pair)
                            if a and b and a != b:
                                adj[b].add(a)
                                labels.update((a, b))
                elif k == 'ecpp' and type(value) == dict:
                    for z, chain in value.items():
                        q = lab(z)
                        if q and type(chain) == list and chain and chain[0][0] in (z, q):
                            ecpp.setdefault(q, chain)
                elif isinstance(value, (list, dict)):
                    visit(value)
    patterns = ('NightSevenForest/Release/*.json.gz', 'FinalNight2400/*/*.json.gz',
                'Night2400/*/*.json.gz', 'AstraFinalAfternoon2400/*/*.json.gz',
                'FlashOvernight2400/*/certs/*.json', 'FlashOvernight2400/Keys7low/718/certs/Closed*.json',
                'Dec02Frontier2400/*/*.json.gz', 'CrossKeys2400/*.json.gz',
                'UnifiedEvening2400/*/*.json.gz', 'Conserved2400/*/Growth*.json.gz')
    for pat in patterns:
        for f in sorted(R.glob(pat)):
            if f.stat().st_size < 1500000:
                visit(data(f))
    return labels, dict(adj), ecpp


@cache
def bank_factors(z, f):
    bank = load_bank()
    return tuple(sorted({p for h in divisors(f + 1) if h > 1
                        for p in bank.lookup(f'{z} {h}') if p > 2}))


@cache
def compute_factors(z, f, limit):
    s = C.sigma(z, f)
    out = {q for q in bank_factors(z, f) if s % q == 0 and isprime(q)}
    for d in divisors(f + 1):
        if d == 1:
            continue
        n = int(cyclotomic_poly(d, z))
        for q in out:
            while n % q == 0:
                n //= q
        if n == 1:
            continue
        if isprime(n):
            if n > 2:
                out.add(n)
        else:
            try:
                factors = factorint(n, limit=limit, use_ecm=False)
            except ValueError:
                factors = {}  # discovery-only failure, not a primality conclusion
            out.update(int(q) for q in factors if q > 2 and n % q == 0 and isprime(q))
    return tuple(sorted(out))


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('p', type=int)
    a.add_argument('h', type=int, nargs='+')
    a.add_argument('--limit', type=int, default=10000)
    args = a.parse_args()
    work = HERE / 'Work'
    labels, adj, ecpp = donors()
    print('donors', len(labels), len(adj), len(ecpp), flush=True)
    registry = load_registry(HERE / 'Registry.json')
    for f in args.h:
        stem = work / f'P{args.p}f{f}'
        seed = stem.with_suffix('.seed').read_text()
        result = Verify.verify_summary(seed, stem.with_suffix('.v22').read_text(), registry=registry, collect_open=True)
        states = [Verify._seed(seed, registry=registry)[1]] + list(result.open_queries[:100])
        hint = set()
        big = set()
        examined = set()
        for state in states:
            for z, e in state.exact:
                s = C.sigma(z, e)
                for q in {z} | adj.get(z, set()):
                    if q != z and s % q == 0:
                        hint.add(q)
                if (z, e) not in examined:
                    examined.add((z, e))
                    fac = compute_factors(z, e, args.limit)
                    if any(q >= 2**64 for q in fac):
                        big.update(q for q in fac if q >= 2**64)
                    hint.update(fac)
        # Additional candidates from donor children of exact or forced bases.
        for p in set(hint) | {q for state in states for q, _ in state.exact}:
            hint.update(adj.get(p, set()))
        hint = [q for q in sorted(hint) if 75000 < q < 2**64 and C.pc.prime64(q)]
        stem.with_suffix('.hints').write_text(''.join(f'{q}\n' for q in hint), encoding='ascii')
        stem.with_suffix('.big').write_text(''.join(f'{q}\n' for q in sorted(big)), encoding='ascii')
        print(args.p, f, 'open', len(result.open_queries), 'rows', len(examined), 'hints', len(hint), 'big', sorted(big), flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
