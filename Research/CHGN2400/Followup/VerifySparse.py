"""Exact sparse-volume consequences of the repeated-divisor certificate."""
from fractions import Fraction
import gzip
import json
from math import gcd, prod
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from VerifyRepeated import P, E, X, N, STEP, require, verify_record

B = 10**2400
BAN = {7, 11, 19, 31}
C = 10**5
U = 2771
CAP = 165
LOW = 2


def cubic_lifts(count):
    m = P
    rr = [x for x in range(2, P) if (x*x+x+1) % P == 0]
    require(len(rr) == 2, 'cubic class count')
    for b in range(1, count+1):
        yield b, m, rr
        nxt = m * P
        rr = [r+k*m for r in rr for k in range(P) if ((r+k*m)**2+(r+k*m)+1) % nxt == 0]
        require(len(rr) == 2, 'non-simple cubic lift')
        m = nxt


def premiums():
    require(pow(N, 3, P) == 1 and pow(N, 3, P*P) != 1, 'cannot force one low internal prime')
    require(X * (STEP+1) ** (P**3-1) > B, 'large internal length correction possible')
    require(X * P ** (19*82) > 2**19*B,
            'cannot bound shifted cubic rows by 82 units')
    require(all(3 ** (3*(P**j-1)) >= P ** (2*j) and 3 ** (P**j-1) >= P ** (2*j)
                for j in range(1,4)) and 3 ** (P**4-1) > B,
            'generic length price overflow')
    # At most one of two block primes can have primitive cubic depth >=2.
    # A correction >=2 would give h>=506. The first nontrivial
    # progression representative is not a divisor, so use the second.
    require(N % (STEP+1) != 0 and X * (2*STEP+1) ** (3*P**2-1) > B,
            'cubic length correction can exceed one')
    require(3**12 >= P*P, 'length price does not pay the shift')
    loss = {}
    for b, m, rr in cubic_lifts(E):
        for x in rr:
            if x >= 3 and x % 2 and x not in BAN and all(x == d or x % d for d in range(3,80,2)):
                if pow(2, x-1, x) == 1:
                    loss[x] = max(loss.get(x, Fraction(1)), Fraction(m*m,x*x))
            if b <= CAP:
                r = x + m*((1-x)*pow(m,-1,STEP) % STEP)
                ac = 1
                for z in range(r, min(N,C*m)+1, STEP*m):
                    ac = ac*z % N
                require(gcd(ac,N) == 1, ('internal price fails',b,x))
    require(len(loss) == 7 and prod(loss.values()) < U, 'exterior loss allowance failed')


def windows(depth):
    kept = set()
    exterior = set()
    powers = [P ** k for k in range(2*E+1)]
    for s in range(533):
        Q = max(5, 2*powers[s]-1)
        base = X*N*Q
        for u in range(CAP+1):
            # At most one internal ordinary row can supply more than LOW.
            # If u reaches depth, multiplicity-one gives a disjoint top-up.
            charge = C*powers[u] if u >= depth else 1
            v = max(0,E-s-LOW-u)
            if base*charge*powers[2*v] > B*U:
                continue
            kept.add(s)
            if 2*base*Q*charge*powers[v] <= 3*B*U:
                exterior.add(s)
    return kept, exterior


def main():
    sys.set_int_max_str_digits(0)
    with gzip.open(HERE/'Repeated.json.gz','rt',encoding='ascii') as f:
        rec = json.load(f)
    require(rec['version'] == 1, 'wrong repeated certificate version')
    depth, count = verify_record(rec)
    # Import from the standard-library parent packet. Verify its actual record,
    # and bind to the exact block, root, and claimed cap rather than any pilot.
    from Verify import case, verify_record as parent_verify
    with gzip.open(HERE.parent/'Certificate.json.gz','rt',encoding='ascii') as f:
        parent = json.load(f)
    require(parent['version'] == 2, 'wrong parent version')
    controls = [r for r in parent['records'] if r['case'] == '13,618:Z' and r['depth'] == CAP+1]
    require(len(controls) == 1 and case('13,618:Z',CAP+1)[0] == N, 'missing simple-divisor cap')
    parent_verify(controls[0])
    premiums()
    old = windows(125)
    new = windows(depth)
    require(old == (set(range(63,533)),set(range(63,430))), 'historical-depth control changed')
    require(depth == 90, 'unexpected bundled multiplicity cutoff')
    lo, force = 133, 395
    require(new == (set(range(lo,533)),set(range(lo,force))), 'unexpected new volume domains')
    require(new[0] < old[0] and new[1] < old[1], 'not a strict strengthening')
    print(f'PASS {count} squared-divisor windows; sparse exterior linear s={lo}..532 only;')
    print(f'any emitter at s={force}..532 must be internal; matched b=125 control s=63..532;')
    print(f'{lo-63} depth exclusions and {430-force} additional internal-emitter depths, relative to the matched control.')


if __name__ == '__main__':
    main()
