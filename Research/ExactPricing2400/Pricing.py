"""Independent integer verifier for a forest-conditioned odd-perfect-number dual.

Run Verify.py, not this module. Discovery is not trusted. See Proof.md.
"""
from functools import cache
from math import gcd, isqrt, prod
from collections import defaultdict

B = 10**2400
# Logs are fixed-point in units of 1/S. Prices use a separate denominator Q.
P, Q = 48, 2**16
S = 2**P
W = 2**(P+24)
STEPS = 28
MAX_EXP = 5030  # independently checked below (3 is the smallest row base)
HENSEL_STEPS = 8
COMPLETION_TRIAL = 10000
# These primes are canonically forbidden on all supplied (13,6) fibers.
# Elsewhere State omits a symbol unless the same absence is justified.
CHARACTER_PRIMES = (7, 11, 19, 31)
CHARACTER_UNIT = 8
EULER_KEY = CHARACTER_UNIT << len(CHARACTER_PRIMES)

# For an odd unit n mod 8 its index (n−1)/2 is a group isomorphism
# into the XOR group on two bits: 3·5≡7 comprises the two generators.

def residue_key(character):
    return ((character&7)-1)//2 | (character&~7)


def decode_key(key):
    return 1+2*(key&3) | (key&~7)


def encode(n, chars):
    residue = n%8
    for i,p in enumerate(chars):
        symbol = pow(n,(p-1)//2,p)
        need(symbol in (1,p-1),'character evaluated at nonunit')
        residue |= (symbol==p-1) << (3+i)
    return residue


ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
MULTIPLICITY = ((1, 0, 101), (1, 2, 51), (37, 99, -187), (19, 51, -46))


def need(condition, why):
    if not condition:
        raise ValueError(why)


def ceildiv(a, b):
    return -(-a//b)


def atanh_twice(a, b):
    """Lower/upper intervals in units 1/W; 0 <= a/b <= 1/3."""
    need(0 <= 3*a <= b and b > 0, 'log range')
    down, up = a*W//b, ceildiv(a*W, b)
    p, q = down, up
    lo, hi = 0, 0
    for i in range(STEPS):
        lo += (2*p)//(2*i+1)
        hi += ceildiv(2*q, 2*i+1)
        p = (p*down//W)*down//W
        q = ceildiv(ceildiv(q*up, W)*up, W)
    # Bound the geometric tail at the exact z<=1/3; q bounds z^(2m+1).
    return lo, hi + ceildiv(9*q, 4)


LN2 = atanh_twice(1, 3)


def scale(interval):
    a, b = interval
    return a//(W//S), ceildiv(b, W//S)


@cache
def logn(n):
    need(n > 0, 'nonpositive logarithm')
    if n == 1:
        return 0, 0
    e = n.bit_length()-1
    b = 1 << e
    lo, hi = atanh_twice(n-b, n+b)
    return scale((lo + e*LN2[0], hi + e*LN2[1]))


def logratio(n, d):
    """Direct log for ratio in [1,2], avoiding cancellation."""
    need(0 < d <= n <= 2*d, 'ratio outside [1,2]')
    if n == d:
        return 0, 0
    return scale(atanh_twice(n-d, n+d))


def sigma(r, a):
    return (r**(a+1)-1)//(r-1)


def val(n, p):
    need(n > 0, 'valuation requires positive integer')
    a = 0
    while n % p == 0:
        a += 1
        n //= p
    return a


def strip(n, support):
    while (g := gcd(n, support)) != 1:
        n //= g
    return n


def trialprime(n):
    return n >= 2 and (n == 2 or n % 2 and not any(n % i == 0 for i in range(3, isqrt(n)+1, 2)))


def permit(r, a, bad):
    return all(((a+1) % b if r % b == 1 else pow(r, a+1, b) != 1) for b in bad)


def is_euler(r, bad):
    return r % 4 == 1 and all((r+1) % b for b in bad)


@cache
def primitive_depth(r, t):
    if r % t in (0, 1):
        return 0
    k, modulus = 1, t*t
    while pow(r, t-1, modulus) == 1:
        k += 1
        modulus *= t
    return k


def index_bound(E, t):
    k, power = 0, t
    while power <= E+1:
        k += 1
        power *= t
    return k


def exact_cap(r):
    lo, hi = 0, MAX_EXP+1
    while hi-lo > 1:
        a = (lo+hi)//2
        if r**a <= B:
            lo = a
        else:
            hi = a
    return lo


class State:
    def __init__(self, fixed, row, prime, extras, targets, small, non3=False):
        self.fixed = dict(fixed)
        need(len(fixed) == len(self.fixed) and fixed[0][0] in ORDER, 'fixed rows')
        self.bad = ORDER[:ORDER.index(fixed[0][0])] + ((3,) if non3 and fixed[0][0] != 3 else ())
        need(non3 is False or 3 in self.bad, 'unproved 3-free branch')
        self.chars = tuple(t for t in CHARACTER_PRIMES if t in self.bad)
        self.fixed_euler = sum(a % 2 for _, a in fixed)
        need(self.fixed_euler <= 1 and all(prime(r) and a >= 1 and r % 2 and r not in self.bad and
              (a % 2 == 0 or (r % 4 == a % 4 == 1)) for r,a in fixed), 'invalid fixed row')
        self.X = prod(r**a for r,a in fixed)
        self.Sx = prod(sigma(r,a)//(1+a%2) for r,a in fixed)
        self.D = strip(self.Sx, prod(self.fixed))
        need(gcd(self.Sx, prod(self.bad)) == 1 and self.X*self.D <= B and
             all(val(self.Sx,r) <= a for r,a in fixed), 'fixed divisibility conflict')
        self.root = tuple(row['roots'])
        self.parents = dict(row['owners'])
        V0 = set(self.root) | self.parents.keys()
        need(len(row['owners']) == len(self.parents) and len(self.root) == len(set(self.root)) and
             set(self.root).isdisjoint(self.parents) and V0.isdisjoint(self.fixed) and
             all(prime(r) and r % 2 == 1 and r not in self.bad for r in V0), 'forest scope')
        need(all(self.D%r == 0 for r in self.root) and
             all(self.D%r != 0 and parent in V0 for r,parent in self.parents.items()), 'owner scope')
        need(isinstance(row['head'],int) and 1 <= row['head'] <= 1024, 'head')
        self.head = row['head']
        # Preserve forest vertices, and price every small exterior prime explicitly.
        need(3 <= small <= 3000 and all(prime(r) and r % 2 == 1 for r in extras), 'extras/small limit')
        self.V = V0 | ({r for r in range(3,small,2) if trialprime(r)} | set(extras)) - set(self.fixed) - set(self.bad)
        self.top = tuple(sorted(self.V - self.parents.keys()))
        kids = defaultdict(list)
        for c,r in self.parents.items():
            kids[r].append(c)
        self.kids = {r:tuple(kids[r]) for r in self.V}
        self.V = frozenset(self.V)
        seen = set()
        todo = list(self.top)
        while todo:
            r = todo.pop()
            need(r not in seen, 'repeated vertex')
            seen.add(r)
            todo.extend(self.kids[r])
        need(seen == self.V, 'cyclic or orphan vertices')
        self.U = prod(self.fixed)*prod(self.V)
        self.outsideD = strip(self.D, self.U)
        self.first = {r: val(self.D,r) for r in self.top}
        need(len(targets) == len(set(targets)) and set(targets) <= (set(self.fixed) | self.V), 'target scope')
        self.targets = tuple(targets)
        self.flows = tuple(self.fixed.get(t,0)-val(self.Sx,t) for t in targets)
        self.hit = {r: targets.index(r) for r in self.V if r in targets}
        self.lmin = small
        self.min_log = logn(self.lmin)[0]
        self.max_abundance = logratio(self.lmin,self.lmin-1)[1]
        self.exterior_small = frozenset(r for r in self.fixed if r<=COMPLETION_TRIAL) | frozenset(
            r for r in self.V if r<=COMPLETION_TRIAL) | frozenset(self.bad)
        self.max_outside = exact_cap(self.lmin)
        # Allow the 3-free inequality only under this actual branch premise.
        self.mult = MULTIPLICITY if 3 in self.bad else MULTIPLICITY[:-1]
        self.mx = tuple(c-a*sum(self.fixed.values())+b*len(self.fixed) for a,b,c in self.mult)
        self.Xalpha = logratio(prod(sigma(r,a) for r,a in fixed), self.X)
        self.needalpha = (scale(LN2)[0]-self.Xalpha[1], scale(LN2)[1]-self.Xalpha[0])
        need(3**(MAX_EXP+1) > B, 'invalid global exponent cap')

    @cache
    def options(self,r,h,euler):
        """Enumerate legal head; tail begins >= the returned exponent."""
        if euler and (self.fixed_euler or not is_euler(r,self.bad)):
            return (), None
        low = max(h,1)
        a = low + ((1-low)%4 if euler else low%2)
        step = 4 if euler else 2
        E = exact_cap(r)
        rows = []
        # Fixed homogeneous cap; the forest stop is only a discovery shortcut,
        # never reused for pricing where reduced costs need not be monotone.
        while a <= E and len(rows) < self.head:
            if permit(r,a,self.bad):
                power = r**a
                G = sigma(r,a)
                residual = strip(G//(1+euler), self.U)
                flow = tuple(val(G,t) - (a if r == t else 0) for t in self.targets)
                kids = tuple(val(G,c) for c in self.kids[r])
                rows.append((a,logn(residual)[0],encode(residual,self.chars),logratio(G,power),flow,kids))
            a += step
        return tuple(rows), (a,E-(E-a)%step) if a <= E else None

    @cache
    def outside_rate(self, strengths, E):
        """Certified log rate that includes every deeper Hensel class."""
        if not strengths:
            return 0
        from Hensel import exterior_rate
        return exterior_rate(self,strengths,E)

    @cache
    def completion_table(self, square, characters):
        mask = (CHARACTER_UNIT << len(self.chars))-1 if square and characters else (7 if square else 3)
        chars = self.chars if square and characters else ()
        minima = {1:0}
        # Sieve all nonadmissible composite integers once, rather than
        # refactoring a whole range for each character class in the DP.
        ban = self.exterior_small | frozenset(r for r in range(3,self.lmin,2) if trialprime(r))
        ok = bytearray(b'\x01')*(COMPLETION_TRIAL+1)
        for r in ban:
            ok[r::r] = bytes(COMPLETION_TRIAL//r)
        for j in range(max(3,self.lmin|1),COMPLETION_TRIAL+1,2):
            if ok[j]:
                character = encode(j,chars)&mask
                if character not in minima:
                    # All odd residues mod 8 and Legendre bits have order 2.
                    minima[character] = logn(j)[0]
        return mask,minima

    @cache
    def completion(self, residue, explicit_euler, characters):
        """Lower log bound on rough complement J, no squarefree assumption."""
        square = self.fixed_euler or explicit_euler
        mask,minima = self.completion_table(square,characters)
        # If its Euler prime is exterior, J P_paid is 1 mod 4 but may be 5 mod 8.
        return minima.get(residue&mask,logn(COMPLETION_TRIAL+1)[0])

    @cache
    def tail_info(self,r):
        E = exact_cap(r)
        # For every real tail row including unusually deep prime bases, LTE
        # gives the following upper bounds without a Nielsen dependency.
        return tuple(0 if r == t else primitive_depth(r,t)+index_bound(E,t) for t in self.targets)


def take(values):
    return min((v for v in values if v is not None), default=None)


def combine(a, b):
    # Group key: high bit holds Euler count, next bits Legendre signs,
    # low two bits index the unit mod 8. For odd residues the group is
    # cyclic of order at most two componentwise, so exponent encoding
    # sends multiplication to XOR and identity to zero.
    if not a or not b:
        return {}
    if len(a)==1 and a.get(0)==0:
        return b
    if len(b)==1 and b.get(0)==0:
        return a
    ans = {}
    for u,x in a.items():
        for v,y in b.items():
            if not (u&v&EULER_KEY):
                key = u^v
                n = x+y
                if key not in ans or ans[key] > n:
                    ans[key] = n
    return ans


class Dual:
    """Integer reduced costs in units 1/(S*Q); zero/one Euler DP."""
    def __init__(self, state, theta, flow, alpha, beta, parity=False, implicit=False, characters=False):
        self.s = s = state
        need(type(theta) == type(alpha) == int and 0 <= theta <= Q and
             len(flow) == len(s.targets) and len(beta) == len(s.mult) and
             all(type(a) == int for a in (*flow, *beta)) and all(b >= 0 for b in beta), 'prices')
        need(type(parity)==type(implicit)==type(characters)==bool and (parity or not characters),'ledger settings')
        self.parity, self.implicit, self.characters = parity,implicit,characters
        self.residue_mask = ((CHARACTER_UNIT << len(s.chars))-1) if characters else 7
        self.theta, self.flow, self.alpha, self.beta = theta, tuple(flow), alpha, tuple(beta)
        self.beta_a = sum(w*c for w,(c,d,_) in zip(beta, s.mult))
        self.beta_b = sum(w*d for w,(c,d,_) in zip(beta, s.mult))

    def alpha_term(self,interval):
        return -self.alpha*interval[self.alpha >= 0]

    def outside_legacy(self):
        """Weighted return <= M * log sigma from direct divisibility."""
        s = self.s
        M = max((ceildiv(w*S, logn(t)[0]) for w,t in zip(self.flow,s.targets) if w>0), default=0)
        if Q-self.theta-M < 0:
            return None
        A = (Q-self.theta-M)*s.min_log - self.beta_a*S
        C = self.beta_b*S - (M + max(0,self.alpha))*s.max_abundance
        if A < 0 or 2*A+C < 0:
            return None
        return A+C

    def paid_exterior(self):
        """Bound positive score for EACH outside column by price*log(r^a).

        The bound deliberately shares subadditive constants across targets;
        do not add separate lower bounds on r. Uniform separate return
        E-critical intercept is charged to actual exterior Euler only.
        """
        s = self.s
        if not self.beta_a and self.alpha <= 0 and not any(w>0 for w in self.flow):
            return 0,0
        strengths = tuple((t,w) for t,w in zip(s.targets,self.flow) if w>0)
        routine, special = 0,0
        extra_alpha = max(self.alpha,0)*s.max_abundance
        for E in range(1,s.max_outside+1):
            odd = E%2
            if odd and (s.fixed_euler or E%4 != 1):
                continue
            a = max(0,self.beta_a*E*S - self.beta_b*S + extra_alpha)
            fraction = ceildiv(a,s.min_log) + s.outside_rate(strengths,E)
            spend = ceildiv(fraction,E)
            if odd:
                special = max(special,spend)
            else:
                routine = max(routine,spend)
        return routine,special

    def exterior_price(self):
        """Uniform fractional cost discounts with independent ordinary/Euler."""
        old = self.outside_legacy()
        if not self.implicit:
            return old
        routine,special = self.paid_exterior()
        limit = Q-self.theta
        if routine > limit or special > limit:
            return old
        # A harmless but effective unconditional outside-Euler mass floor.
        # It can be added at this theta because it uses only the unclaimed
        # part of outside mass. Do not assume a distinct Euler outside C.
        extra = (limit-special)*self.s.min_log
        return extra if old is None else max(old,extra)

    @cache
    def node(self,r,h):
        s = self.s
        children = tuple(z for z in s.kids[r])
        ans = {}
        if h == 0:
            ans = {0:0}
            for c in children:
                ans = combine(ans,self.node(c,0))
            # combine may reuse an identity operand; never mutate memoized children.
            ans = dict(ans)
        def update(pair):
            for key,score in pair.items():
                if key not in ans or ans[key] > score:
                    ans[key] = score
        lnr = logn(r)[0]
        shift = self.beta_b*S
        for euler in (0,1):
            options, tail = s.options(r,h,euler)
            for a,G,rem,li,flows,kids in options:
                cost = (Q*lnr-self.beta_a*S)*a + shift + self.theta*G + self.alpha_term(li)
                cost -= S*sum(w*z for w,z in zip(self.flow, flows))
                key = residue_key(rem&self.residue_mask) if self.parity else 0
                pair = {key | (EULER_KEY if euler else 0):cost}
                for c,k in zip(children,kids):
                    pair = combine(pair,self.node(c,k))
                update(pair)
            if tail is not None:
                a0,a1 = tail
                # Keep the exponent window finite especially for an occupied
                # negative-flow target: its exact global size cannot exceed B.
                slope = Q*lnr-self.beta_a*S + (self.flow[s.hit[r]]*S if r in s.hit else 0)
                a = a0 if slope >= 0 else a1
                loss = sum(w*z for w,z in zip(self.flow,s.tail_info(r)) if w>0)
                rc = a*slope + shift - (loss*S) - max(self.alpha,0)*logratio(r,r-1)[1]
                # Non-self flows for unfixed tail are deliberately relaxed.
                # Tail row issues no booked output: its paid residue is 1,
                # not a guessed actual residual.
                pair = {EULER_KEY if euler else 0:rc}
                for c in children:
                    pair = combine(pair,self.node(c,0))
                update(pair)
        return ans

    def lower(self):
        s = self.s
        euler_extra = self.exterior_price()
        if euler_extra is None:
            return None
        base = Q*logn(s.X)[0] + self.theta*logn(s.outsideD)[0]
        base += S*(sum(w*z for w,z in zip(self.flow,s.flows)) + sum(w*z for w,z in zip(self.beta,s.mx)))
        base += self.alpha*s.needalpha[self.alpha < 0] # use lower of product
        totals = {residue_key(encode(s.outsideD,s.chars)&self.residue_mask) if self.parity else 0:0}
        for r in s.top:
            totals = combine(totals,self.node(r,s.first[r]))
        self.node.cache_clear()
        lower = take(value + (0 if s.fixed_euler or key&EULER_KEY else euler_extra) +
                     (self.theta*s.completion(decode_key(key & ~EULER_KEY),bool(key&EULER_KEY),self.characters)
                      if self.parity else 0)
                     for key,value in totals.items())
        return None if lower is None else base+lower
