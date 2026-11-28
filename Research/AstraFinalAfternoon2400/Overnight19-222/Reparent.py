"""DISCOVERY: re-parent shared compulsory factors to raise the forest lower bound."""
import gzip, json, sys, time
from math import gcd
sys.path.insert(0, 'Research/Nov25/Compose')
sys.path.insert(0, 'Research/Session20261126')
import Compose as C
from PivotCheck import floor10, exact_leaf

B = 10**2400
BINDIR = 'Research/AstraFinalAfternoon2400/Overnight19-222/'
sys.path.insert(0, 'Research/AstraFinalAfternoon2400/Nineteen')
import Pock


def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def val(n, q):
    v = 0
    while n % q == 0:
        n //= q; v += 1
    return v


def nonsupport(x, U_):
    while True:
        g = gcd(x, U_)
        if g == 1:
            return x
        x //= g


def main():
    packet = json.loads(gzip.decompress(open(BINDIR+'Overnight19222.json.gz', 'rb').read()))
    book = {int(k): v for k, v in packet['ecpp'].items()}
    idx = [int(a) for a in ','.join(sys.argv[1:]).split(',') if a] or [4]
    for bi in idx:
        br = packet['branches'][bi]
        P = tuple(tuple(x) for x in br['prefix'])
        s = C.State(P)
        roots = set(int(z) for z in br['roots'])
        edges = {int(a): int(b) for a, b in br['owners']}

        def bound():
            return C.Forest(s, sorted(roots), list(edges.items()), 128).lower()[0]
        best = bound()
        print('branch', P, 'start floor', floor10(best), flush=True)
        t0 = time.time()
        for rnd in range(8):
            F = C.Forest(s, sorted(roots), list(edges.items()), 128, record=True)
            b, mark = F.lower()
            path = list(F.witness(mark))
            owner = {a: b for a, b in edges.items()}
            kids = {}
            for a, b in edges.items():
                kids.setdefault(b, []).append(a)
            improved = False
            for z, ff, Cv in path:
                if (ff+1)*z.bit_length()*0.30103 > 900:
                    continue
                S = sig(z, ff)//(2 if ff % 2 else 1)
                # candidate factors of S that are already forest nodes owned elsewhere
                rem = S
                cands = set()
                for q in list(F.V):
                    if q != z and q in owner and owner[q] != z and S % q == 0:
                        cands.add(q)
                for q in sorted(cands):
                    old = owner[q]
                    edges[q] = z
                    nb = bound()
                    if nb > best:
                        best = nb
                        improved = True
                        print('  floor', floor10(nb), 'reparent', q, old, '->', z, '(%.0fs)' % (time.time()-t0), flush=True)
                        if nb > B:
                            break
                    else:
                        edges[q] = old
                if best > B:
                    break
            if best > B or not improved or time.time()-t0 > 900:
                break
        b2 = exact_leaf(list(P), sorted(roots), list(edges.items()), 128)
        print('FINAL floor', floor10(best), 'rec2', floor10(b2), 'closed', best > B and b2 > B, flush=True)
        out = json.load(open(BINDIR+'reparent_tmp.json')) if __import__('os').path.exists(BINDIR+'reparent_tmp.json') else {}
        out[str(P)] = {'prefix': [list(x) for x in P], 'roots': sorted(roots),
                       'owners': [[a, b] for a, b in edges.items()], 'head': 128,
                       'floor': floor10(best), 'floor2': floor10(b2),
                       'closed': bool(best > B and b2 > B)}
        json.dump(out, open(BINDIR+'reparent_tmp.json', 'w'))


if __name__ == '__main__':
    main()
