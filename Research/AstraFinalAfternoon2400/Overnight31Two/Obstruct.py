"""Final obstruction data: root caps, saved-forest witness paths, and generated ECPP inventory."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(HERE), str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from PivotCheck import C  # noqa: E402
from FastForest import FastForest, sigma_odd  # noqa: E402
from Replay import valuation  # noqa: E402
import sympy
import Grow31

B = 10 ** 2400
HS = [4, 6, 130, 150, 172, 178, 222, 240, 250, 280, 282]


def digits(n):
    return len(str(n)) - 1


def permitted_count_span(z, H):
    """first H permitted even/odd candidates from f0 and the resulting tail exponent."""
    bad = (19, 7, 11)
    out = []
    f = 2
    while len(out) < H:
        if all(((f + 1) % b if z % b == 1 else pow(z, f + 1, b) != 1) for b in bad):
            out.append(f)
        f += 2
    return out, f


def main():
    table = {}
    for h in HS:
        fp = HERE / 'Work' / f'best_{h}.json'
        if not fp.exists():
            continue
        d = json.loads(fp.read_text())
        s = C.State([(31, 2), (331, h)])
        roots = list(d['roots'])
        head = int(d['head'])
        base = digits(s.X * s.D)
        rootinfo = []
        capsum = base
        for z in roots:
            v = valuation(s.D, z)
            span, ftail = permitted_count_span(z, head)
            cap = v * digits(z) + len(str(z)) * 0 + (ftail - v) * 0
            # node(z,v) <= z^ftail (tail); gain over base term z^v
            capdigits = (ftail - v) * (len(str(z)) - 1)
            rootinfo.append({'prime': z, 'digits': len(str(z)), 'v': v,
                             'tail_exponent': ftail, 'node_cap_extra10': capdigits})
            capsum += capdigits
        ff = FastForest(s, roots, [tuple(e) for e in d['owners']], head, record=True)
        v, mark = ff.lower()
        wit = []
        for (z, f, Cv) in ff.witness(mark):
            wit.append({'z_digits': len(str(z)), 'z': str(z)[:40], 'f': f,
                        'C_digits': len(str(Cv)) if Cv and Cv > 1 else 0,
                        'C_prime': bool(sympy.isprime(Cv)) if Cv and Cv > 1 else None})
        table[h] = {'first': h, 'roots': rootinfo, 'base10': base,
                    'needed_gain10': max(0, 2400 - base),
                    'head': head, 'owners': len(d['owners']),
                    'fastforest_floor10': digits(v),
                    'root_capsum10': capsum,
                    'witness': wit}
        print(json.dumps({'h': h, 'ff10': digits(v), 'gap': 2400 - digits(v),
                          'wit': [(w['z_digits'], w['f'], w['C_digits'], w['C_prime'])
                                  for w in wit]}), flush=True)
    (HERE / 'Obstruction.json').write_text(json.dumps(table, indent=1))
    # ECPP inventory
    gen = json.loads((HERE / 'ecpp_gen.json').read_text())
    inv = sorted((len(str(k)), len(v)) for k, v in gen.items())
    print('generated chains', len(gen), 'max subject digits', max(d for d, _ in inv) if inv else 0)
    print('digit histogram', {d: sum(1 for x, _ in inv if x == d) for d in sorted({x for x, _ in inv})})


if __name__ == '__main__':
    main()
