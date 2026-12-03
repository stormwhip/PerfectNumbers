"""Reconstruct the pinned h6 residual coordinate seeds for local searches."""
import gzip
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / 'Dec04Frontier2400' / 'Root1930'
PAIRED = ROOT / 'Paired'
L = runpy.run_path(str(PAIRED / 'Leaves.py'))
V = L['M']['Verify']
BASE = L['registry']()
ANCHOR = 43534329360652033
REMAIN = {16: (16, 18), 22: (2, 4, 6, 8, 10, 12, 16),
          2: (2, 4, 6, 8, 10, 12, 20, 24, 26, 28, 30, 36, 40, 42)}
END = {16: (6, 10, 36, 40, 42, 46, 48), 18: (4, 6, 10)}
OVERLAY = json.loads((PAIRED / 'H6Overlay2Receipt.json').read_bytes())['remaining']


def packet(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def seed(anchor, exponent, v137=None):
    pivot, heights = OVERLAY[str(anchor)]
    assert exponent in REMAIN[anchor] and exponent in heights
    s = L['M']['seed'](2, 6) + f'exact {ANCHOR} {anchor}\nexact {pivot} {exponent}\n'
    if v137 is not None:
        assert anchor == 16 and v137 in END[exponent]
        s += f'exact 137 {v137}\n'
    return s


def cases():
    baseline = packet(PAIRED / 'End16.json.gz')['rows']
    for x, ys in END.items():
        prior = packet(PAIRED / f'KGe16x{x}Partial.json.gz')['proof']
        assert prior[:3] == ['s', 137, 'I']
        assert {int(y) for y, node in prior[3].items()
                if node == ['?'] and f'KGe16x{x}I{y}' not in baseline} == set(ys)
        for y in ys:
            yield f'KGe16x{x}I{y}', seed(16, x, y), 3
    for anchor in (22, 2):
        for x in REMAIN[anchor]:
            yield f'KGe{anchor}x{x}', seed(anchor, x), 2


if __name__ == '__main__':
    assert __debug__
    w = HERE / 'Work'
    w.mkdir(exist_ok=True)
    for name, s, depth in cases():
        b, st = V._seed(s, BASE)
        # The local h6 abundance theorem excludes 5 unconditionally.
        # The conditional exclusion of 7 is applied only if already forced v3>=4 (v3>=3 in sigma implies even exponent >=4).
        condition = (V._arithmetic(st).sigma % 27 == 0)
        (w / f'{name}.seed').write_text(s + 'ban 5\n' + ('ban 7\n' if condition else ''), encoding='ascii', newline='\n')
        allow = w / f'{name}.allow'
        if not allow.exists():
            allow.write_text(''.join(f'{p}\n' for p, _ in st.exact if p >= 2**64), encoding='ascii', newline='\n')
        print(name, depth, 'ban5+7' if condition else 'ban5', flush=True)
