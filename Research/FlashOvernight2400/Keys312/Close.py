"""Close open (h,e) coordinates with harvested odd-multiplicity factors + explicit Euler split.

For an open coordinate (exact v_31=2, v_331=h, v_p=e) every certified prime r with
odd multiplicity in the forced product D must be completed by the unknown factor H,
unless r can be the single Euler prime.  We therefore evaluate both exhaustive
positions for each harvested r:

  branch 1  v_r(N)=1      -> r is the Euler prime; sigma(r)=r+1 contributes (r+1)/2
                             and every other odd-multiplicity prime needs a completion
                             copy (no Euler coupon left);
  branch 2  v_r(N)>=2     -> r^2*sigma_odd(r^2) is forced and grows without bound in v_r.

The coordinate is closed when both branch bounds strictly exceed 10^2400.
Discovery side: acceptance re-derives every integer from the frozen prefix.
"""
import json
import sys
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Core312 as K

B = K.B
RT = K.RT


def dg(n):
    return len(str(n)) - 1


def known_of(h, e, D, extra):
    """Certified primes dividing the forced product, with the small-row split of Core312."""
    A, Z, rs = K.rough(h)
    p = max(rs)
    y = K.S(p, e) // (1 + e % 2)
    small, a_res = K.primeparts(y)
    known = set(q for q in rs if q != p) | set(small) | set(extra)
    return known, y, a_res, Z, rs, p


def bound_generic(L, D, known, Z, p, e, h):
    """The frozen third-row bound with the supplied odd-multiplicity prime set."""
    qex = bool(e % 2)
    odds = sorted(q for q in known if K.val(D, q) % 2)
    ks = 1
    for q in odds:
        ks *= q
    elig = [q for q in odds if q % 4 == 1 and gcd(q + 1, K.BAD) == 1]
    h0 = ks if qex else min([ks] + [ks // q for q in elig])
    if Z > 1 and gcd(D // Z, Z) == 1 and gcd(ks, Z) == 1 and isqrt(Z) ** 2 != Z:
        if qex or Z % 4 == 3:
            h0 *= RT + 1
        else:
            h0 = min(h0 * (RT + 1), ks)
    h0 = max(h0, 1)
    pe = p ** (e - K.val(K.rough(h)[0], p))
    em = max(1, isqrt(Z) // (2 * 31 ** 2 * pe))
    emc = max([1] + [K.iroot(Z ** n, d) // (2 * 31 ** 2 * pe)
                     for (n, d) in K.COUPLED.get(h, ())])
    return L * max(h0, em, emc), max(h0, em, emc)


def euler_branch(h, e, L, D, known, Z, p, r):
    """Branch v_r(N)=1: r is the Euler prime. Returns (bound, detail) or None if impossible."""
    if r % 4 != 1 or gcd(r + 1, K.BAD) > 1:
        return None
    if e % 2 or K.val(D, r) != 1:
        return None
    q = (r + 1) // 2
    P1 = L // gcd(L, q) * q
    # Euler is now fixed at r: every other odd-multiplicity known prime needs a completion copy.
    kn = set(known)
    fac, rest = K.primeparts(q)
    kn |= set(fac)
    if rest > 1 and rest < 2 ** 64 and K.prime64(rest):
        kn.add(rest)
    ks = 1
    for t in kn:
        if t == r:
            continue
        if K.val(P1, t) % 2:
            ks *= t
    if Z > 1 and gcd(D // Z, Z) == 1 and isqrt(Z) ** 2 != Z:
        ks *= RT + 1
    ks = max(ks, 1)
    c = K.val(K.rough(h)[0], p)
    pe = p ** (e - c)
    em = max(isqrt(Z) // (2 * 31 ** 2 * pe), 1)
    emc = max([1] + [K.iroot(Z ** n, d) // (2 * 31 ** 2 * pe)
                     for (n, d) in K.COUPLED.get(h, ())])
    H = max(ks, em, emc)
    return P1 * H, {'P1dig': dg(P1), 'ks': ks, 'H': H, 'rest': rest}


def even_branch(L, r):
    """Branch v_r(N)>=2: minimal forced extra r*sigma_odd(r^2)."""
    return L * r * K.S(r, 2)


def main():
    G = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    fac = json.loads((HERE / 'Factor312.json').read_bytes())
    # merge every harvest produced by Find2/Find3/...
    harv = {}
    for h in K.HS:
        if str(h) not in fac:
            continue
        for e, row in fac[str(h)].items():
            found = {int(q): k for q, k in row['oddfound'].items()}
            if found:
                harv[(h, int(e))] = found
    for fp in HERE.glob('Find*.json'):
        d = json.loads(fp.read_bytes())
        for key, v in d.items():
            h, e = map(int, key.split(':'))
            merged = dict(harv.get((h, e), {}))
            merged.update({int(q): k for q, k in v['found'].items()})
            harv[(h, e)] = merged
    fz = K.frozen_remaining()
    out = {}
    for h in K.HS:
        if fz[h] is None:
            continue
        for e, L, D in K.candidates(h):
            if e not in fz[h]['remaining']:
                continue
            base = fac[str(h)][str(e)]['bound10']
            if 2400 - base > G:
                continue
            known, y, a_res, Z, rs, p = known_of(h, e, D, set())
            b0, H0 = bound_generic(L, D, known, Z, p, e, h)
            best = dg(b0)
            src = 'frozen'
            # 1) plain completion with all harvested odd-multiplicity primes
            ext = {r for r in harv.get((h, e), {}) if K.val(D, r) % 2}
            if ext:
                b1, H1 = bound_generic(L, D, known | ext, Z, p, e, h)
                if dg(b1) > best:
                    best, src = dg(b1), 'plain'
            # 2) explicit Euler split for each eligible harvested r
            for r in sorted(ext):
                if r % 4 != 1 or gcd(r + 1, K.BAD) > 1:
                    continue
                eb = euler_branch(h, e, L, D, known | ext, Z, p, r)
                nb = even_branch(L, r)
                if eb is None:
                    continue
                cand = min(eb[0], nb)
                if dg(cand) > best:
                    best, src = dg(cand), f'euler@{r}'
            closed = best >= 2400
            out[f'{h}:{e}'] = {'base10': base, 'best10': best, 'closed': closed,
                               'src': src, 'factors': {str(q): harv.get((h, e), {}).get(q, 1) for q in sorted(ext)},
                               'gap_before': 2400 - base, 'gap_after': 2400 - best}
            if closed:
                print('CLOSED h=%d e=%d base=%d best=%d src=%s factors=%s' % (
                    h, e, base, best, src, ext), flush=True)
    (HERE / 'Close.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf8')
    n = sum(1 for v in out.values() if v['closed'])
    print('closed', n, 'of', len(out), flush=True)
    for k, v in sorted(out.items(), key=lambda kv: kv[1]['gap_after'])[:15]:
        print(k, v, flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
