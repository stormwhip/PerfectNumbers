"""Whole-first (31,2) forest measurement with donor graphs transplanted between firsts.

Discovery measurement only: Compose.Forest (frozen) computes the integer lower bound.
Prime labels are re-checked at acceptance time, not here.
"""
import gzip
import json
import sys
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parents[1]
sys.path.insert(0, str(RES / 'Nov25' / 'Compose'))
sys.path.insert(0, str(RES / 'Session20261126'))
import Compose as C

W = RES / 'AstraFinalAfternoon2400' / 'Overnight31Two' / 'Work'
HY = RES / 'UnifiedEvening2400' / 'Hybrid' / 'StatesV2-31.json.gz'
B = 10 ** 2400


def load_best():
    out = {}
    for fp in W.glob('Best*.json'):
        d = json.loads(fp.read_bytes())
        out[fp.name] = {'h': int(d['h']), 'head': int(d['head']), 'roots': [int(q) for q in d['roots']],
                        'owners': [tuple(int(y) for y in e) for e in d['owners']]}
    return out


def load_hybrid():
    d = json.loads(gzip.decompress(HY.read_bytes()))
    out = []
    for tr in d['trees']:
        out.append({'rows': [tuple(r) for r in tr['rows']],
                    'roots': [int(q) for q in tr['roots']],
                    'owners': [tuple(int(y) for y in e) for e in tr['owners']],
                    'head': int(tr['head'])})
    return out


def measure(h, roots, owners, head, tag):
    t = time.time()
    s = C.State([(31, 2), (331, h)])
    roots = [q for q in roots if s.D % q == 0 and q not in s.rows]
    V = set(roots) | {q for q, z in owners} | {z for q, z in owners}
    keep = []
    for q, z in owners:
        if q in V and z in V and q not in roots and s.D % q and q not in s.rows and q not in (31, 331):
            keep.append((q, z))
    # drop owners not reachable from roots
    kids = {}
    for q, z in keep:
        kids.setdefault(z, []).append(q)
    seen = set()
    stack = list(roots)
    order = []
    while stack:
        z = stack.pop()
        if z in seen:
            continue
        seen.add(z)
        order.append(z)
        stack.extend(kids.get(z, ()))
    keep = [(q, z) for q, z in keep if z in seen and q in seen]
    try:
        v = C.Forest(s, roots, dict(keep), head).lower()[0]
        fl = len(str(v)) - 1
    except Exception as e:  # noqa: BLE001
        fl = f'ERR {type(e).__name__} {e}'
    print(f'{tag} h={h} head={head} roots={len(roots)} owners={len(keep)} floor={fl} '
          f'sec={round(time.time()-t,1)}', flush=True)
    return fl


def main():
    h = int(sys.argv[1])
    head = int(sys.argv[2])
    mode = sys.argv[3] if len(sys.argv) > 3 else 'best'
    bests = load_best()
    hyp = load_hybrid()
    A, rs = None, None
    s = C.State([(31, 2), (331, h)])
    d = json.loads((W / f'Best{h}.json').read_bytes())
    roots = [int(q) for q in d['roots']]
    owners = [tuple(int(y) for y in e) for e in d['owners']]
    if mode == 'best':
        measure(h, roots, owners, head, 'best')
    else:
        pool = list(owners)
        src = ['best']
        for name, b in sorted(bests.items()):
            if b['h'] != h:
                pool += b['owners']
                src.append(name)
        for tr in hyp:
            pool += tr['owners']
            src.append('hybrid%d' % tr['rows'][1][1])
        for tr in hyp:
            if tr['rows'][1][1] == h:
                roots = tr['roots']
        pool = list(dict.fromkeys(pool))
        measure(h, roots, pool, head, 'union%d' % len(src))


if __name__ == '__main__':
    assert __debug__
    main()
