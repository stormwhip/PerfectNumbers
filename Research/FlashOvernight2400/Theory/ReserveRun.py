"""Apply the new reserve denominator f to the exact high-grid frontier.

Calls the frozen rebate/price kernel at Research/DualKeyBreakthrough2400/Theory/ReserveGrid.py
(read-only) and records the surviving (i,j) cells per exact alpha in
certs/ReserveGrid<f>.json.  Independent axis pass is AxisRun.py.

Usage: python -I -S -B -X int_max_str_digits=0 ReserveRun.py <f> [--record]
"""
import sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory'
sys.path.insert(0, str(FROZEN))


def main():
    assert __debug__
    f = int(sys.argv[1])
    import ReserveGrid
    z = ReserveGrid.run(f, 18)
    out = HERE / 'certs' / f'ReserveGrid{f}.json'
    out.parent.mkdir(exist_ok=True)
    hist = json.loads((FROZEN.parent / 'B' / 'Rebate.json').read_bytes())['remaining_by_exact_alpha']
    print('f', f, 'before', [len(v) for v in hist.values()],
          'after', [len(v) for v in z['remaining_by_alpha'].values()], flush=True)
    removed = {a: [tuple(x) for x in hist[a] if list(x) not in z['remaining_by_alpha'][a]]
               for a in hist}
    print('removed per alpha', {a: len(v) for a, v in removed.items()}, 'total', sum(len(v) for v in removed.values()), flush=True)
    if '--record' in sys.argv:
        out.write_text(json.dumps(z, separators=(',', ':')) + '\n', encoding='utf8')
        print('recorded', out, flush=True)
    elif (HERE / 'certs' / f'ReserveGrid{f}.json').exists():
        assert z == json.loads((HERE / 'certs' / f'ReserveGrid{f}.json').read_bytes())
        print('replay matches recorded cert', flush=True)


if __name__ == '__main__':
    main()
