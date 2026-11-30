"""Negative result: the frozen small-input recursion cannot reach 66 digits.

`Conserved2400/D/Abundance.py 66` aborts on its first state with no forced
pending prime, because the remaining abundance already exceeds 2 while unfixed
bases are unconstrained there.  The natural repair -- add every certified small
child of the already chosen rows -- is attempted here and still aborts, so the
56-digit tax of Abundance.py 56 is the frozen ceiling of this recursion.

This file documents the failure; it is not a proof step and cannot be used as a
certificate.  Exit code 0 means "the repair was attempted and the recursion
still fails", which is the recorded outcome.
"""
from functools import cache
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Conserved2400'/'D'))
import Abundance as ab

base_children = ab.children

def attempt(K):
    extra = {}
    @cache
    def children(r, h):
        old, ratio = base_children(r, h)
        return old | extra.get((r, h), {}), ratio
    ab.children = children
    rounds = 0
    while rounds < 8:
        rounds += 1
        try:
            ab.bound(K)
            raise AssertionError('unexpected success: the frozen tax must stay at 56')
        except ArithmeticError as err:
            tag, known, minimum, nodes = err.args[0]
            assert tag == 'open'
            changed = False
            for (r, h) in known.items():
                old, _ = children(r, h)
                n = (r**(h+1)-1)//(r-1)
                for p in ab.ps:
                    if p not in old and n % p == 0:
                        v, m = 0, n
                        while m % p == 0: m //= p; v += 1
                        extra.setdefault((r, h), {})[p] = v
                        changed = True
            children.cache_clear()
            if not changed:
                print('NO-GO K=%d: state with no forced prime still over-abundant' % K)
                print('  known exponents', known, 'next allowed base', minimum, 'nodes', nodes)
                return 'open'
    return 'round limit'

if __name__ == '__main__':
    assert __debug__
    assert attempt(int(sys.argv[1]) if len(sys.argv) > 1 else 66) == 'open'
