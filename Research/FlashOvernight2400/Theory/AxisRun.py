"""Apply the new reserve denominator f to the surviving high single axes.

Calls the frozen price kernel at Research/DualKeyBreakthrough2400/Theory/AxisReserve.py
(read-only) and records the row flags in certs/AxisReserve<f>.json.

Usage: python -I -S -B -X int_max_str_digits=0 AxisRun.py <f> [--record]
"""
import sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory'
sys.path.insert(0, str(FROZEN))


def main():
    assert __debug__
    f = int(sys.argv[1])
    import AxisReserve
    z = AxisReserve.run(f)
    out = HERE / 'certs' / f'AxisReserve{f}.json'
    out.parent.mkdir(exist_ok=True)
    hist = json.loads((FROZEN / 'AxisReserve12.json').read_bytes())['rows']
    for root in z['rows']:
        for h in z['rows'][root]:
            z['rows'][root][h] = [bool(x) for x in z['rows'][root][h]]
    closed = sum(1 for root in z['rows'] for h, v in z['rows'][root].items() if not v[0])
    print('f', f, 'axis rows', {r: len(v) for r, v in z['rows'].items()},
          'killed rows', closed, flush=True)
    changed = {}
    for root in z['rows']:
        changed[root] = {h: v for h, v in z['rows'][root].items()
                         if h in hist.get(root, {}) and v != hist[root][h]}
    print('changed vs f=12', json.dumps(changed), flush=True)
    if '--record' in sys.argv:
        out.write_text(json.dumps(z, separators=(',', ':')) + '\n', encoding='utf8')
        print('recorded', out, flush=True)


if __name__ == '__main__':
    main()
