"""Try re-rooting every Slim donor pack at each residual 3-row (11,48) cell; report best floor."""
import sys, json, gzip
from pathlib import Path
from functools import cache
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
from Heads1148 import C, Recheck, bank, pock, T, B, K, P4

REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}
SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'
PACKS = ['F2','F8','F10','F18','F22','F28','F30']
_cache = {}


def pack(src):
    if src not in _cache:
        _cache[src] = json.load(gzip.open(SLIM / (src + '.json.gz')))
    return _cache[src]


def graft(P, src):
    s = C.State(P)
    d = pack(src)
    vertices = {y for y, z in d['edges']} | set(d['roots']) | set(P4)
    roots = sorted(y for y in vertices if s.D % y == 0 and y not in s.rows)
    seen = set(roots); edges = []
    while True:
        new = [(y, z) for y, z in d['edges'] if z in seen and y not in seen and y not in s.rows and y not in s.bad]
        if not new: break
        edges += new; seen.update(y for y, z in new)
    return s, roots, edges, d


def main():
    ecpp = {}
    for src in PACKS:
        ecpp.update(pack(src).get('ecpp', {}))
    ecpp.update(bank().get('ecpp', {}))
    ck = Recheck(ecpp, {})
    pr = cache(lambda y: pock(y) if y in P4 else ck.prime(y))
    out = {}
    for f in (12, 16):
        r = K[f]
        for h in REM[f]:
            P = [(11,48), (T, f), (r, h)]
            best = (0, None, 0, 0)
            for src in PACKS:
                s, roots, edges, d = graft(P, src)
                if not roots:
                    continue
                try:
                    C.validate_forest(s, roots, edges, 96, pr)
                    v = C.Forest(s, roots, edges, 96).lower()[0]
                except Exception as e:
                    print('ERR', f, h, src, type(e).__name__, e, flush=True)
                    continue
                fl = len(str(v)) - 1
                if fl > best[0]:
                    best = (fl, src, len(roots), len(edges))
            out[f'{f}:{h}'] = dict(floor=best[0], src=best[1], roots=best[2], edges=best[3])
            print(f, h, 'best floor', best[0], 'src', best[1], 'roots', best[2], 'edges', best[3], flush=True)
    (H / 'assess48b.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
