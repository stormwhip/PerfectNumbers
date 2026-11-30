"""(19,46) q^6: square-completion augmentation probe on the 57 unconditional open cells.

Only reads frozen modules (Compose / Other46).  Computes, for each open (f,g) cell:
  base = X*D, D = nonsupport(S,X);  small-prime factorisation of D (trial division to LIMIT);
  C_full / C_excl = square-completion multiplier of D's odd-valuation primes
  (excluding at most the largest known 1 mod 4 prime as possible Euler);
  W_plain / W_opt = existing Compose.Forest node products.
  B_aug = min(base*C_excl*W_plain, base*C_full*W_opt)   [rigorous unconditional bound]
Prints per-cell decimal floors and any cell whose B_aug > 10^2400.
"""
import sys, json, time
from pathlib import Path
from math import isqrt, prod

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O

C = O.C
B = O.B
q, g0, g1, Dp = O.q, O.g0, O.g1, O.D
vs, ee, ck = O.extras()
LIMIT = 10 ** 6
primes_all = None


def primes_upto(N):
    c = bytearray([1]) * (N + 1)
    c[0] = c[1] = 0
    for i in range(2, isqrt(N) + 1):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    return [i for i in range(2, N + 1) if c[i]]


def split_small(n, primes):
    known = {}
    rem = n
    for p in primes:
        if rem % p == 0:
            e = 0
            while rem % p == 0:
                rem //= p
                e += 1
            known[p] = e
            if rem == 1:
                break
        if p * p > rem:
            break
    return known, rem


def completion(known, rem, roots=frozenset()):
    """Lower bound on prod of r over odd-valuation primes of D, and its Euler-excluded variant.

    Root primes are excluded: Compose.Forest node() already multiplies z^{f} with f the
    actual (even) exponent >= v_D, so their completion is already inside the forest value.
    """
    odd = [p for p, e in known.items() if e % 2 and p not in roots]
    full = prod(odd) if odd else 1
    cand = [p for p in odd if p % 4 == 1]
    excl = full // max(cand) if cand else full
    extra = 1
    if rem > 1:
        s = isqrt(rem)
        if s * s != rem and rem % 4 == 3:
            # some prime > LIMIT with odd exponent and = 3 mod 4 => not Euler
            extra = LIMIT if LIMIT >= 3 else 3
    return excl * extra, full * extra, odd, rem, extra


def cell(f, g, head=32):
    st = C.State([(19, 46), (q, 6), (g0, f), (Dp, g)])
    assert not st.conflict, (f, g)
    rr, ed = O.graph(st, vs, ee, 1)
    C.validate_forest(st, rr, ed, head, ck)
    F = C.Forest(st, rr, ed, head)
    w_plain = F.base
    for z, h in F.c.items():
        w_plain *= F.node(z, h, 0)
    # optional-Euler single-root replacement (as Compose.Forest.lower)
    w_opt = None
    for z, h in F.c.items():
        v = F.base
        for y, j in F.c.items():
            v *= F.node(y, j, 1 if y == z else 0)
        if w_opt is None or v < w_opt:
            w_opt = v
    known, rem = split_small(st.D, primes_all)
    c_excl, c_full, odd, remx, extra = completion(known, rem, frozenset(rr))
    a1 = st.base * c_excl * (w_plain // st.base)
    a2 = st.base * c_full * (w_opt // st.base)
    aug = min(a1, a2)
    return dict(f=f, g=g, d_digits=len(str(st.D)), rem_digits=len(str(remx)),
                odd_cnt=len(odd), extra=extra,
                floor_old=len(str(F.lower()[0])) - 1,
                floor_aug=len(str(aug)) - 1, closed_aug=aug > B)


def main():
    global primes_all
    t0 = time.time()
    primes_all = primes_upto(LIMIT)
    print("primes", len(primes_all), round(time.time() - t0, 1), flush=True)
    pt = REPO / 'Research/DualKeyBreakthrough2400/F/Forest238.json'
    forest = json.loads(pt.read_text(encoding='utf8'))
    opens = sorted((list(map(int, k.split(','))) for k, v in forest.items() if v[0] == 'open'))
    print("open cells", len(opens), flush=True)
    out = []
    for i, (f, g) in enumerate(opens):
        r = cell(f, g)
        out.append(r)
        print(f"{f},{g} old={r['floor_old']} aug={r['floor_aug']} odd={r['odd_cnt']} "
              f"Ddig={r['d_digits']} rem={r['rem_digits']} extra={r['extra']} "
              f"{'CLOSED' if r['closed_aug'] else ''}", flush=True)
    closed = [r for r in out if r['closed_aug']]
    print("aug-closed", len(closed), "of", len(out), "seconds", round(time.time() - t0, 1))
    (REPO / 'Research/FlashOvernight2400/Batch/probe46_out.json').write_text(json.dumps(out))


if __name__ == '__main__':
    assert __debug__
    main()
