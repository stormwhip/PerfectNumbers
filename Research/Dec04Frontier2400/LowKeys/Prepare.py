"""Prepare exact V22 first-fiber seeds. Discovery outputs go in Work/."""
from pathlib import Path
import sys
import json
import random

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / s) for s in ('Night2400', 'ProofTreeV22', 'AstraFinalAfternoon2400/Overnight31Two')]
from VerifyFibers import C, B, live
from BigPrime import _decimal_json_subjects, certify_ecpp

Q19 = 109912203092239643840221
Q7 = 4534166740403
OPEN7 = (2, 4, 6, 12, 22, 28, 30, 36, 40, 42, 46, 58)


def domain(p, q):
    s = C.State([(p, 18)])
    c = C.valuation(s.D, q)
    assert s.D % q == 0 and c == 1
    out = []
    f = c
    while s.base // q**c * q**f <= B:
        k = [(p, 18), (q, f)]
        if s.possible(q, f, c) and live(C.State(k)):
            out.append(f)
        f += 1
    return out, f


def main():
    from EcppGen import make_chain
    work = HERE / 'Work'
    work.mkdir(exist_ok=True)
    for p, q in [(19, Q19), (7, Q7)]:
        vals, tail = domain(p, q)
        print(p, q, len(vals), tail, vals, flush=True)
        for f in vals if p == 19 else OPEN7:
            s = f'V22SEED1\nbound 2400\nexact {p} 18\nexact {q} {f}\n'
            if p == 7:
                s += 'ban 19\n'
            (work / f'P{p}f{f}.seed').write_text(s, encoding='ascii')
    (work / 'large.txt').write_text(str(Q19) + '\n', encoding='ascii')
    f = HERE / 'Registry.json'
    if not f.exists():
        random.seed(1918)
        rows = make_chain(Q19, verbose=True)
        assert certify_ecpp(Q19, rows)
        f.write_text(json.dumps({'schema': 'V22ECPP1', 'ecpp': _decimal_json_subjects({str(Q19): rows})},
                                indent=2) + '\n', encoding='ascii')


if __name__ == '__main__':
    main()
