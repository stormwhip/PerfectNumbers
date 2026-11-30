"""Check which closed-case forests root the whole D, and whether open residuals divide them."""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State  # noqa: E402

E, P = 18, 4534166740403


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def val(n, q):
    c = 0
    while n % q == 0:
        n //= q
        c += 1
    return c


def main():
    pkt = load_packet()
    cases = pkt['cases']
    for hs, row in sorted(cases.items(), key=lambda kv: int(kv[0])):
        h = int(hs)
        s = State([(7, E), (P, h)])
        roots = row['roots']
        cov = 1
        for q in roots:
            cov *= q ** max(1, val(s.D, q))
        # base after rooted factors
        base = s.base
        for q in roots:
            base //= q ** max(1, val(s.D, q))
        # what D-factor part is left in base?
        print('h=%2d D=%4d bits roots=%2d rooted_cover_bits=%4d base_bits=%4d' % (
            h, s.D.bit_length(), len(roots), cov.bit_length(), base.bit_length()), flush=True)
    # open residuals vs corresponding closed D
    fact = json.loads((HERE / 'factorized718.json').read_text(encoding='utf-8'))
    pairs = [(22, 68), (28, 86), (30, 92)]
    for ho, hc in pairs:
        s_o = State([(7, E), (P, ho)])
        s_c = State([(7, E), (P, hc)])
        row = cases[str(hc)]
        print('open h=%d residual vs closed h=%d: residual | D(closed)=%s' % (
            ho, hc, s_c.D % int(fact[str(ho)]['residual']) == 0), flush=True)
        # which closed roots divide the open residual
        res = int(fact[str(ho)]['residual'])
        hits = [q for q in row['roots'] if res % q == 0]
        print('   closed roots dividing residual:', hits, flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
