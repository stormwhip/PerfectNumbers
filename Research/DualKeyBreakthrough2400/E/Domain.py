"""Exact first/second-pivot domains for (19,30)."""
from pathlib import Path
import sys
from math import gcd, prod
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
import Compose as C
from sympy import isprime

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701

F1 = [24229, 32579, 886799, 327689, 10857851, 48837672001]
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
Q12 = 130027
Q18 = 42409


def live(s):
    return (not s.conflict and s.base <= B and
            prod(C.sigma(z, f) for z, f in s.rows.items()) <= 2*s.X)


def domain(P0, q):
    s = C.State(P0)
    assert live(s) and s.D % q == 0
    c = C.valuation(s.D, q)
    scale = s.base // q**c
    kids = {}
    f = c
    while scale * q**f <= B:
        if s.possible(q, f, c):
            child = list(P0) + [(q, f)]
            st = C.State(child)
            if live(st):
                kids[f] = st
        f += 1
    return kids, f


def first():
    kids, tail = domain([(P, E)], T)
    print('first domain:', sorted(kids), 'tail', tail)
    return kids


def second(f, q):
    P0 = [(P, E), (T, f)]
    kids, tail = domain(P0, q)
    print('\nf=%d pivot %d  D bits %d base bits %d' % (f, q, C.State(P0).D.bit_length(), C.State(P0).base.bit_length()))
    print('  H_f:', sorted(kids), 'tail', tail, 'count', len(kids))
    for h, st in sorted(kids.items())[:3]:
        print('   h=%d rows %s D_new bits %d base bits %d fixed_euler %s'
              % (h, [(z, e) for z, e in st.rows.items()], st.D.bit_length(), st.base.bit_length(), st.fixed_euler))
    return kids, tail


if __name__ == '__main__':
    k = first()
    assert len(k) == 23 and 62 not in k
    print('open after historical 19 closures:', [f for f in k if f in (1, 2, 12, 18)])
    second(1, 48837672001)
    second(2, Q2)
    second(12, Q12)
    second(18, Q18)
