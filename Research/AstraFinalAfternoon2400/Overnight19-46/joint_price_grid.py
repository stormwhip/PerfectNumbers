"""Discovery: joint price over (v_A6, v_D) for the q^6 first fiber of (19,46).

For each even (f,g) run Price46.price on the prefix (19^46, q^6, A6^f, D^g) and record whether
the integer-weighted lower bound V exceeds B=10^2400 (then the pair is impossible).
Discovery only; the acceptance verifier re-runs the price for the pairs actually used.
"""
import sys, time, json
sys.set_int_max_str_digits(0)
from pathlib import Path
R = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R/"Research/FinalNight2400/TenNext"), str(R/"Research/FinalNight2400/Ten"),
                str(R/"Research/Night2400/B"), str(R/"Research/Night2400"),
                str(R/"Research/RootFiveNext")]
from Price46 import price, B

q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
D = 1252106774386973

WEIGHTS = tuple(int(x) for x in sys.argv[1].split(',')) if len(sys.argv) > 1 else (1, 2, 1, 1)
FS = list(range(2, 29, 2))
GS = list(range(2, 35, 2))
out = {}
t0 = time.time()
for f in FS:
    for g in GS:
        t = time.time()
        V, Q, E, XC = price([(19, 46), (q, 6), (A6, f), (D, g)], list(WEIGHTS))
        out['%d,%d' % (f, g)] = {'excluded': bool(V > B), 'secs': round(time.time() - t, 2)}
        if time.time() - t > 10:
            print('slow pair', f, g, round(time.time() - t, 1), flush=True)
    ex = [g for g in GS if out['%d,%d' % (f, g)]['excluded']]
    print('f=%2d excluded g:' % f, ex, ' total %.0fs' % (time.time() - t0), flush=True)
json.dump({'weights': list(WEIGHTS), 'results': out}, open('joint_price_%s.json' % ''.join(map(str, WEIGHTS)), 'w'), indent=0)
print('DONE weights', WEIGHTS, 'excluded', sum(1 for v in out.values() if v['excluded']), 'of', len(out),
      'time %.0fs' % (time.time() - t0))
