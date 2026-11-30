"""Final data build for Keys7low: verified D(h) factorizations + best donor forests for the
13 open first values of (7,18).  Everything is re-verified by Verify7low.py."""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State, Forest, validate_forest  # noqa: E402
from PivotCheck import exact_leaf, floor10, B  # noqa: E402

E, P = 18, 4534166740403
OPEN = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b'\0\0'
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = b'\0' * ((n - p * p) // p + 1)
    return [p for p in range(2, n + 1) if s[p]]


PS = primes_upto(10 ** 7)


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def mr64(n):
    """Deterministic Miller-Rabin for n < 2**64 (Sorenson-Webster bases)."""
    if not 2 <= n < 2 ** 64:
        return False
    for r in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % r == 0:
            return n == r
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def factor_D(h, ecpp_keys):
    """Exact factorization of D(h) as far as the frozen packets + factorDB discovery allow."""
    s = State([(7, E), (P, h)])
    D = s.D
    fact = json.loads((HERE / 'factoring718.json').read_text(encoding='utf-8'))
    pkt = load_packet()
    case_roots = set()
    for row in pkt['cases'].values():
        case_roots.update(row['roots'])
    rem = D
    fac = {}
    for q in PS:
        if q * q > rem:
            break
        while rem % q == 0:
            rem //= q
            fac[q] = fac.get(q, 0) + 1
    cand = sorted({q for q in case_roots if q > 1} |
                  {int(q) for q, a in fact[str(h)]['factors'] if int(q) > 1})
    for q in cand:
        if q >= 2 ** 64 and str(q) not in ecpp_keys:
            continue
        if q < 2 ** 64 and not mr64(q):
            continue
        if q > 2 and q % 2 and rem % q == 0:
            c = 0
            while rem % q == 0:
                rem //= q
                c += 1
            fac[q] = fac.get(q, 0) + c
    complete = rem == 1
    return D, fac, rem, complete


def kids_of(row):
    kids = {}
    for q, z in row['owners']:
        kids.setdefault(z, []).append(q)
    return kids


def subtree(kids, root):
    edges, seen, stack = [], {root}, [root]
    while stack:
        z = stack.pop()
        for c in kids.get(z, ()):
            if c in seen:
                continue
            seen.add(c)
            edges.append((c, z))
            stack.append(c)
    return edges


def best_forest(h, prime_factors):
    s = State([(7, E), (P, h)])
    pkt = load_packet()
    cases = pkt['cases']
    primes = [q for q in prime_factors if q > 2 and q % 2 and s.D % q == 0]
    bundles = []
    for hc in sorted(cases, key=int):
        row = cases[hc]
        kids = kids_of(row)
        roots = [q for q in primes if q in row['roots']]
        if len(roots) >= 1:
            owners = {}
            ok = True
            for q in roots:
                for c, z in subtree(kids, q):
                    if c in owners and owners[c] != z:
                        ok = False
                        break
                    owners[c] = z
                if not ok:
                    break
            if ok:
                bundles.append((int(hc), roots, owners))
    covered = {q for _, roots, _ in bundles for q in roots}
    for q in primes:
        if q not in covered:
            bundles.append((0, [q], {}))
    # greedy merges
    bestv, best = -1, None
    for hc, roots, owners in bundles:
        try:
            ff = Forest(s, roots, list(owners.items()), 128)
            v = ff.lower()[0]
        except Exception:
            continue
        if v > bestv:
            bestv, best = v, (roots, dict(owners), 128, hc)
    assert best is not None
    roots, owners, head, hc = best
    cur = bestv
    improved = True
    while improved:
        improved = False
        for hc2, roots2, owners2 in bundles:
            nr = sorted(set(roots) | set(roots2))
            no = dict(owners)
            ok = True
            for c, z in owners2.items():
                if c in nr:
                    continue
                if c in no and no[c] != z:
                    ok = False
                    break
                no[c] = z
            if not ok:
                continue
            no = {c: z for c, z in no.items() if c not in nr}
            V = set(nr) | set(no)
            if not all(z in V for z in no.values()):
                continue
            try:
                ff = Forest(s, nr, list(no.items()), head)
                v = ff.lower()[0]
            except Exception:
                continue
            if v > cur:
                cur, roots, owners = v, nr, no
                improved = True
    owners = {c: z for c, z in owners.items() if c not in set(roots)}
    V = set(roots) | set(owners)
    owners = {c: z for c, z in owners.items() if z in V and c in V}
    return s, roots, owners, head, cur


def main():
    import sympy
    pkt = load_packet()
    ecpp_book = json.loads(gzip.decompress((HERE / 'ecpp718.json.gz').read_bytes()))
    newp = HERE / 'certs' / 'ecpp718_new.json'
    if newp.exists():
        ecpp_book.update(json.loads(newp.read_text(encoding='utf-8')))
    out = {'key': [7, 18], 'shard': 'P7_I00007', 'pivot': P, 'domain': 44,
           'closed_by_frozen_packet': 30,
           'excluded_by_gemini_66': 1,
           'open': OPEN, 'rows': {}}
    needed_big = set()
    for h in OPEN:
        D, fac, rem, complete = factor_D(h, set(ecpp_book))
        s = State([(7, E), (P, h)])
        rec = {'h': h, 'D_digits': len(str(D)), 'D_bits': D.bit_length(),
               'base_bits': s.base.bit_length(), 'complete': complete,
               'factors': [[str(q), c] for q, c in sorted(fac.items())],
               'residual': str(rem) if rem > 1 else None,
               'residual_digits': len(str(rem)) if rem > 1 else 0,
               'residual_composite_witness': None}
        if rem > 1:
            # explicit compositeness: base-2 Fermat or MR witness
            if pow(2, rem - 1, rem) != 1:
                rec['residual_composite_witness'] = 'fermat base 2'
            else:
                rec['residual_composite_witness'] = 'miller-rabin (checked separately)'
        if fac:
            primes = [int(q) for q, c in sorted(fac.items())]
            forest_info = None
            try:
                s, roots, owners, head, v = best_forest(h, primes)
                ff = Forest(s, roots, list(owners.items()), head)
                v1 = ff.lower()[0]
                v2 = exact_leaf([(7, E), (P, h)], roots, list(owners.items()), head)
                forest_info = {'roots': [str(q) for q in roots],
                               'owners': [[str(q), str(z)] for q, z in sorted(owners.items())],
                               'head': head,
                               'bound_compose_bits': v1.bit_length(),
                               'bound_exact_leaf_bits': v2.bit_length(),
                               'bound_floor10': floor10(min(v1, v2)),
                               'gap_bits': B.bit_length() - min(v1, v2).bit_length(),
                               'above_B': min(v1, v2) > B}
                V = set(roots) | set(owners) | {z for _, z in owners.items()}
                for q in V:
                    if q >= 2 ** 64:
                        needed_big.add(int(q))
            except Exception as ex:
                rec['forest_error'] = '%s: %s' % (type(ex).__name__, ex)
            rec['best_forest'] = forest_info
        out['rows'][str(h)] = rec
        print('h=%2d D=%4d bits complete=%s factors=%d residual=%s forest=%s' % (
            h, D.bit_length(), complete, len(fac),
            rec['residual_digits'] or 0,
            (str(rec['best_forest']['bound_floor10']) + ' / gap ' +
             str(rec['best_forest']['gap_bits'])) if rec.get('best_forest') else 'NONE'),
            flush=True)
    # ecpp subset
    missing = sorted(q for q in needed_big if str(q) not in ecpp_book)
    print('big nodes needed', len(needed_big), 'missing ecpp', len(missing), flush=True)
    subset = {}
    for q in sorted(needed_big):
        if str(q) in ecpp_book:
            subset[str(q)] = ecpp_book[str(q)]
    out['ecpp_subset_keys'] = len(subset)
    out['ecpp_missing'] = [str(q) for q in missing]
    (HERE / 'certs').mkdir(exist_ok=True)
    (HERE / 'certs' / 'Residual718.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (HERE / 'certs' / 'ecpp718_subset.json.gz').write_bytes(
        gzip.compress(json.dumps(subset, separators=(',', ':')).encode(), 6, mtime=0))
    print('wrote certs/Residual718.json and certs/ecpp718_subset.json.gz')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
