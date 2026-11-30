"""Assess (11,48) residual second-layer cells f=12,16: gap to B under the F10 graft."""
import sys, json, gzip
from pathlib import Path
from math import prod
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
from Heads1148 import C, Recheck, bank, pock, T, B, K, P4
from functools import cache

REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}


def forest(rows, src='F10'):
    s = C.State(rows)
    d = json.load(gzip.open(H.parents[1] / 'UnifiedEvening2400/B/Slim' / (src + '.json.gz')))
    k = K[rows[1][1]]
    vertices = {y for y, z in d['edges']} | set(d['roots']) | {k} | set(P4)
    roots = sorted(y for y in vertices if s.D % y == 0 and y not in s.rows)
    seen = set(roots); edges = []
    while True:
        new = [(y, z) for y, z in d['edges'] if z in seen and y not in seen and y not in s.rows and y not in s.bad]
        if not new: break
        edges += new; seen.update(y for y, z in new)
    return s, roots, edges, d


def main():
    ck = Recheck(bank()['ecpp'], {})
    pr = cache(lambda y: pock(y) if y in P4 else ck.prime(y))
    out = {}
    for f in (12, 16):
        r = K[f]
        s, roots, edges, d = forest([(11,48),(T,f)])
        assert pr(T) and pr(r)
        ff = C.Forest(s, roots, edges, 96)
        base = ff.base
        vs = {z: ff.node(z, c, 0) for z, c in ff.c.items() if z != r}
        v0 = base
        for v in vs.values(): v0 *= v
        v1 = min([v0] + [v0 // v * ff.node(z, ff.c[z], 1) for z, v in vs.items()])
        fl0 = len(str(v0)) - 1; fl1 = len(str(v1)) - 1
        print('f', f, 'pivot', r, 'base floor', len(str(base))-1, 'v0 floor', fl0, 'v1 floor', fl1, flush=True)
        for h in REM[f]:
            sig = C.sig_odd(r, h)
            val = r ** h * C.nonsupport(sig, ff.U)
            b = val * (v1 if h % 2 == 0 else v0)
            gap = len(str(B // b)) if b < B else -len(str(b // B))
            out[f'{f}:{h}'] = dict(floor=len(str(b))-1, gap=gap)
            print('  h', h, 'cell floor', len(str(b))-1, 'gap-to-B digits', len(str(B))-1 - (len(str(b))-1), flush=True)
    (H / 'assess48.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
    print('min gaps', sorted(out.items(), key=lambda kv: kv[1]['gap'])[:12])


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
