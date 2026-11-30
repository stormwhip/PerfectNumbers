"""(19,46) q^6: parameter sweep for the closest open cells.

Options per cell: graph bank variant (extras / emitgraph extended modes) and head cap.
Reports decimal floor of Compose.Forest.lower under each option, plus the top-level
square-completion gain with rough trial-division limits.
Read-only w.r.t. frozen files.
"""
import sys, json, time
from pathlib import Path
from math import isqrt, prod

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O

C, B = O.C, O.B
q, g0, g1, Dp = O.q, O.g0, O.g1, O.D
CELLS = [(10, 2), (16, 16), (4, 18), (16, 6), (2, 14), (2, 26), (28, 2), (16, 10),
         (6, 18), (4, 8), (8, 10), (8, 16)]


def primes_upto(n):
    c = bytearray([1]) * (n + 1)
    c[0] = c[1] = 0
    for i in range(2, isqrt(n) + 1):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    return [i for i in range(2, n + 1) if c[i]]


PR = {}


def get_primes(lim):
    if lim not in PR:
        PR[lim] = primes_upto(lim)
    return PR[lim]


def split_small(n, primes):
    known, rem = {}, n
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


def floor10(x):
    return len(str(x)) - 1


def run(head, bank, lim):
    vs, ee, ck = bank()
    out = []
    for (f, g) in CELLS:
        st = C.State([(19, 46), (q, 6), (g0, f), (Dp, g)])
        if st.conflict:
            out.append(((f, g), 'conflict'))
            continue
        rr, ed = O.graph(st, vs, ee, 1)
        try:
            C.validate_forest(st, rr, ed, head, ck)
        except Exception as e:
            out.append(((f, g), 'invalid:' + str(e)[:40]))
            continue
        F = C.Forest(st, rr, ed, head)
        w = F.lower()[0]
        known, rem = split_small(st.D, get_primes(lim))
        odd = [p for p, e in known.items() if e % 2 and p not in rr]
        c = prod(odd) if odd else 1
        extra = 1
        if rem > 1 and isqrt(rem) ** 2 != rem and rem % 4 == 3:
            extra = lim
        aug = min(w * c * extra, w * c * extra)  # conservative: only plain case
        out.append(((f, g), floor10(w), floor10(w * c), floor10(w * c * extra), len(str(rem))))
    return out


def bank_extras():
    return O.extras()


def bank_trace():
    vs, ee, ck = O.emitgraph('trace')
    # extend with Q46 pack labels (as Other46.extras does)
    pack = json.loads((O.HERE / 'Q46.json').read_bytes())
    ec = dict(pack['ec'])
    edges = list(map(tuple, pack['edges']))
    labels = set(vs) | {O.NNEW} | set(pack['roots']) | {a for a, b in edges}

    def ck2(z):
        if str(z) in ec:
            v = z
            for row in ec[str(z)]:
                assert row[0] == v
                v = C.pc.level(*row)
            assert C.pc.prime64(v)
            return True
        return ck(z)
    return sorted(labels), sorted(set(ee) | set(edges)), ck2


def bank_loops():
    vs, ee, ck = O.emitgraph(24, 'brace')
    pack = json.loads((O.HERE / 'Q46.json').read_bytes())
    ec = dict(pack['ec'])
    edges = list(map(tuple, pack['edges']))
    labels = set(vs) | {O.NNEW} | set(pack['roots']) | {a for a, b in edges}

    def ck2(z):
        if str(z) in ec:
            v = z
            for row in ec[str(z)]:
                assert row[0] == v
                v = C.pc.level(*row)
            assert C.pc.prime64(v)
            return True
        return ck(z)
    return sorted(labels), sorted(set(ee) | set(edges)), ck2


def main():
    t0 = time.time()
    for name, bank in [('extras', bank_extras), ('trace', bank_trace), ('loops24brace', bank_loops)]:
        for head in (32, 256, 1024):
            try:
                res = run(head, bank, 10 ** 7)
            except Exception as e:
                print(name, head, 'ERR', repr(e)[:200], flush=True)
                continue
            print(f"== bank={name} head={head} t={round(time.time()-t0)}s", flush=True)
            for r in res:
                print('  ', r, flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
