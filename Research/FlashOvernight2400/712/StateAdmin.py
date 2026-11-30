"""Build the exact state of the 59 frozen remaining (7,12) parent rows. Only statistics printed.

No big integers printed; no big JSON loaded into the model context.
"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'DualKeyBreakthrough2400/A/Next712'))

from Domain import space
from Local import A, H
import VerifyForest
exact_state = VerifyForest.exact_state
val = VerifyForest.val

NB = Path(__file__).resolve().parents[2] / 'DualKeyBreakthrough2400/A/Next712'
UE = Path(__file__).resolve().parents[2] / 'UnifiedEvening2400/B'
CE = Path(__file__).resolve().parents[2] / 'Conserved2400/E'


def prime_bank():
    ps = set()
    ecpp = {}
    for name in ('Bank.json',):
        d = json.loads((NB / name).read_bytes())
        ps.update(d['primes'])
        ecpp.update(d.get('ecpp', {}))
    for pth in [UE / n for n in ('ExtraChains.json', 'SplitChains.json', 'GrowChains.json', 'Accepted.json')] + \
               [CE / n for n in ('Chains.json', 'NextChains.json', 'Small3Chains.json', 'Factors.json')] + \
               [NB / n for n in ('Pack1.json', 'Pack2.json', 'Donors1.json', 'Fiber1.json', 'Fiber2.json', 'Fiber3.json', 'Transfer1.json', 'Transfer2.json')]:
        if not pth.exists():
            continue
        d = json.loads(pth.read_bytes())
        if isinstance(d, dict):
            if 'primes' in d:
                ps.update(d['primes'])
            if 'ecpp' in d:
                ecpp.update(d['ecpp'])
            for k, v in d.items():
                if isinstance(v, dict) and 'ecpp' in v:
                    ecpp.update(v['ecpp'])
                if isinstance(v, list) and v and isinstance(v[0], int):
                    ps.update(v)
    for pth in list(UE.glob('Seven-12-*.json.gz')) + list(UE.glob('Tail7-*.json.gz')):
        import gzip
        d = json.loads(gzip.decompress(pth.read_bytes()))
        ecpp.update(d.get('ecpp', {}))
    # primes appearing as nodes in donor edges
    for pth in sorted(CE.glob('Growth-712-*.json')):
        d = json.loads(pth.read_bytes())
        for q, z in d.get('extra', []):
            ps.add(q); ps.add(z)
    ps.update(int(k) for k in ecpp)
    return ps, ecpp


def trial_primes(limit=100000):
    sieve = bytearray([1]) * limit
    sieve[0:2] = b'\x00\x00'
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(limit) if sieve[i]]


def strip_known(D, ps):
    fac = {}
    u = D
    for p in sorted(ps):
        if p * p > u:
            if u > 1 and u in ps:
                pass
            break
        if u % p == 0:
            c = 0
            while u % p == 0:
                u //= p
                c += 1
            fac[p] = c
    if u in ps:
        fac[u] = 1
        u = 1
    return fac, u


def report():
    rows = space()
    res = json.loads((NB / 'Residual.json').read_bytes())
    rem = res['remaining']
    ps, ecpp = prime_bank()
    tp = trial_primes()
    print('universe primes', len(ps), 'small', len(tp))
    print('tag | n | bits X | bits D | bits base | D-known-primes | unknown bits | live | pivot/exps')
    cells = 0
    for tag in sorted(rem):
        P = rows[tag]
        live, X, D, n = exact_state(P, (19,))
        s = A.C.State(P)
        # known factorisation of D
        fac, u = strip_known(D, ps)
        for p in tp:
            if p not in fac and u % p == 0:
                c = 0
                while u % p == 0:
                    u //= p
                    c += 1
                fac[p] = c
        bits = lambda x: x.bit_length()
        v = rem[tag]
        if v is None:
            info = 'NULL(cell=1)'
            cells += 1
        else:
            z = v['pivot']
            ex = v['exponents']
            cells += len(ex)
            info = f'pivot {bits(z)}b exps={len(ex)}'
            assert D % z == 0, tag
        print(f'{tag:12s} n={n} X={bits(X)} D={bits(D)} base={bits(s.base)} '
              f'known={len(fac)} unk={"NA" if u == 1 else bits(u)} live={live} | {info}')
    print('cells total', cells)


if __name__ == '__main__':
    assert __debug__
    report()
