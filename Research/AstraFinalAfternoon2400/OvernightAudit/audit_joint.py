"""Audit chunk: independent weighted-price recomputation for the joint q^6 (v_A6, v_D) grid.

Usage: python audit_joint.py <first_f_index> <end_f_index>
Writes joint_audit_<start>_<end>.json with {pair: {V_gt_B, E_count, V_bits}}.
"""
import sys, json, time
from itertools import product
from audit_price import weighted_price, B

Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
D = 1252106774386973
FS = list(range(2, 29, 2))
GS = list(range(2, 35, 2))
W = [1, 2, 1, 1]


def main():
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else len(FS)
    out = {}
    t0 = time.time()
    for f in FS[lo:hi]:
        for g in GS:
            V, Qv, caps, E = weighted_price([(19, 46), (Q, 6), (A6, f), (D, g)], W)
            out['%d,%d' % (f, g)] = {'VgtB': bool(V > B), 'E': len(E),
                                     'Vbits': V.numerator.bit_length() - V.denominator.bit_length()}
        ex = [g for g in GS if out['%d,%d' % (f, g)]['VgtB']]
        print('f=%2d excluded' % f, ex, 'elapsed %.0fs' % (time.time() - t0), flush=True)
    json.dump(out, open('joint_audit_%d_%d.json' % (lo, hi), 'w'), indent=0)
    print('wrote chunk', lo, hi, 'pairs', len(out), 'excluded',
          sum(1 for v in out.values() if v['VgtB']), 'time %.0fs' % (time.time() - t0))


if __name__ == '__main__':
    main()
