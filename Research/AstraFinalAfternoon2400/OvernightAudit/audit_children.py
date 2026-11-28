"""Audit stage 2: recompute published second-child exclusions with the independent price.

Usage: python audit_children.py [tokens...]   token = A6:<f> or A10:<f>
Without arguments computes all 13 and writes children_audit.json.
"""
import sys, json, time
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit_price import weighted_price, B

Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
A10 = 4098026841288271
PATH = HERE / 'children_audit.json'


def main():
    all_tokens = ['A6:%d' % f for f in range(30, 39, 2)] + \
                 ['A10:%d' % f for f in range(22, 37, 2)]
    tokens = sys.argv[1:] or all_tokens
    if PATH.exists():
        out = json.load(open(PATH))
    else:
        out = {}
    t0 = time.time()
    for tok in tokens:
        kind, fs = tok.split(':')
        f = int(fs)
        t = time.time()
        if kind == 'A6':
            V, Qv, caps, E = weighted_price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
            w = [2, 4, 2]
        else:
            w = [2, 4, 0 if f >= 28 else 2]
            V, Qv, caps, E = weighted_price([(19, 46), (Q, 10), (A10, f)], w)
        assert V > B, (tok, 'not excluded')
        out[tok] = {'VgtB': True, 'E': len(E), 'weights': w, 'secs': round(time.time() - t, 1)}
        print(tok, 'excluded V>B, E entries', len(E), 'in', out[tok]['secs'], 's', flush=True)
        json.dump(out, open(PATH, 'w'), indent=0)
    done = sum(1 for k in all_tokens if k in out)
    print('stage2 progress %d/13; this run %.1fs' % (done, time.time() - t0))
    if done == 13:
        print('PASS stage2: all 13 published children excluded by the independent price')


if __name__ == '__main__':
    main()
