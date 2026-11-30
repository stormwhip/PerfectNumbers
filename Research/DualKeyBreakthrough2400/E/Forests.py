"""Try exact forest lower bounds on the remaining (19,30) first fibers."""
from pathlib import Path
import sys, time
from math import gcd, prod
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
import Compose as C

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701

F1 = [24229, 32579, 886799, 327689, 10857851, 48837672001]   # D for f=1
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977

def prime_trivial(q):
    assert q > 2
    return True

def try_forest(s, roots, owners, head, label):
    C.validate_forest(s, roots, owners, head, prime_trivial)
    f = C.Forest(s, roots, owners, head)
    low, mark = f.lower()
    print('%-34s D bits %5d roots %2d head %3d  lower bits %5d  >B %s' %
          (label, s.D.bit_length(), len(roots), head, low.bit_length(), low > B), flush=True)
    return low > B

def main():
    # f=1: D fully factored into small primes
    s1 = C.State([(P,E),(T,1)])
    print('f=1 base bits', s1.base.bit_length(), 'D == prod?',
          s1.D == prod(F1), 'fixed_euler', s1.fixed_euler)
    assert s1.D == prod(F1)
    for head in (100, 1000):
        try_forest(s1, F1, {}, head, 'f=1 roots=fact(D)')
    # permutations: pick subsets to own others? try owners edges to some
    # f=2: D = 3*13*Q2
    s2 = C.State([(P,E),(T,2)])
    print('f=2 base bits', s2.base.bit_length(), 'D == 3*13*Q2?', s2.D == 3*13*Q2)
    for head in (100, 1000):
        try_forest(s2, [3,13,Q2], {}, head, 'f=2 roots=3,13,Q2')

if __name__ == '__main__':
    main()
