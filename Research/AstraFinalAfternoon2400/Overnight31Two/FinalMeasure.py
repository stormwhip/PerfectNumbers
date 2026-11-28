"""Final measurement of the saved best forests with the acceptance recurrences."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(HERE), str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from PivotCheck import C, exact_leaf  # noqa: E402

B = 10 ** 2400
HS = [4, 6, 130, 150, 172, 178, 222, 240, 250, 280, 282]


def digits(n):
    return len(str(n)) - 1


def main():
    out = {}
    for h in HS:
        fp = HERE / 'Work' / f'best_{h}.json'
        if not fp.exists():
            continue
        d = json.loads(fp.read_text())
        s = C.State([(31, 2), (331, h)])
        roots = list(d['roots'])
        owners = [tuple(e) for e in d['owners']]
        head = int(d['head'])
        base = digits(s.X * s.D)
        need = max(0, 2400 - base)
        t0 = time.time()
        try:
            lo = C.Forest(s, roots, {q: z for q, z in owners}, head).lower()[0]
        except Exception as e:
            lo = 0
            print('err C.Forest', h, e)
        t1 = time.time()
        try:
            ex = exact_leaf([(31, 2), (331, h)], roots, owners, head)
        except Exception as e:
            ex = 0
            print('err exact_leaf', h, e)
        t2 = time.time()
        out[h] = {'first': h, 'roots': roots, 'head': head,
                  'owners': len(owners),
                  'some_ge64': sum(1 for q, _ in owners if q >= 2 ** 64),
                  'base10': base, 'needed_gain10': need,
                  'forest_floor10': digits(lo) if lo else None,
                  'exact_leaf_floor10': digits(ex) if ex else None,
                  'both_strict': bool(lo > B and ex > B),
                  'gap10': 2400 - digits(min(lo, ex)) if lo and ex else None,
                  'file': str(fp.name),
                  'sec_forest': round(t1 - t0, 1), 'sec_exact': round(t2 - t1, 1)}
        print(json.dumps(out[h]), flush=True)
    (HERE / 'ResidualTable.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
