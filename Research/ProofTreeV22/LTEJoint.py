"""Exact bounded joint LTE supply for two caller-authenticated odd primes.

cap=floor(B/X), exterior=floor(B/(XD)), blocks a partition of D such
that every prime dividing D divides one of the blocks. X contains all
exact components; g,h are their exact residual target deficits. A False
return means insufficient strength or an exhausted deterministic work cap.
"""
from fractions import Fraction
from functools import lru_cache
from importlib.util import spec_from_file_location, module_from_spec
from math import lcm
from pathlib import Path

_here = Path(__file__).resolve().parent
_spec = spec_from_file_location('_v22_lte_joint_util', _here / 'LTESupply.py')
if _spec is None or _spec.loader is None:
    raise ImportError('local LTE supply helper unavailable')
_util = module_from_spec(_spec)
_spec.loader.exec_module(_util)
_Limit = _util._Limit
_cost = _util._cost
_first_base = _util._first_base
_small_composite = _util._small_composite
_root_ladder = _util._root_ladder
MAX_TARGET = (1 << 64) - 1
MAX_GAP = 512
MAX_WEIGHT = 64
MAX_ORDER = 8192
MAX_CAP_BITS = 12000
MAX_BLOCKS = 128
MAX_EXCLUDED = 1024
MAX_CLASSES = 8192
MAX_ROOTS = 100_000
MAX_LIFT_BITS = 32_000_000
MAX_PAIRS = 400_000
MAX_ROWS = 100_000
MAX_POWER_BITS = 131_072
MAX_PRODUCT_BITS = 262_144
MAX_COMPLEMENTS = 64
MAX_LINEAR_WORK = 50_000
MAX_LADDER_STORAGE = 32_000_000
MAX_TABLE_BITS = 16 * 1024 * 1024
MAX_FERMAT_KEYS = 10_000
MAX_FERMAT_BITS = 512
MAX_FERMAT_WORK = 10_000_000


def _index(shape, d, p, v, q, w):
    """Least affordable shape candidate; None if the exact valuations clash.

    A zero-supply target sets its valuation to None and imposes no index
    restriction. The other order can be divisible by either target.
    """
    n = d
    for t, e in ((p, v), (q, w)):
        if e is None:
            continue
        te = t**e
        if n % (te*t) == 0:
            return None
        n = lcm(n, te)
    if shape == 2:
        if n % 2 == 0:
            return None
        first, step, minimum = 1, 2, 3
    else:
        if n % 4 == 0:
            return None
        first, step, minimum = (1, 2, 6) if n % 2 == 0 else (2, 4, 6)
    k = first + step * max(0, (minimum - n * first + n * step - 1) // (n * step))
    # Each forbidden multiplier set is a single class modulo a distinct
    # odd prime; at most two of three consecutive progression terms fail.
    for _ in range(3):
        if (v is None or k % p) and (w is None or k % q):
            return n*k - 1
        k += step
    raise AssertionError('impossible index classes')


def _index_limit(cap):
    # Largest n=a+1 with 3^a <= cap; exact binary search.
    hi = cap.bit_length() + 1
    lo = 0
    while hi - lo > 1:
        mid = (lo + hi)//2
        if 3**mid <= cap:
            lo = mid
        else:
            hi = mid
    return lo + 1


@lru_cache(maxsize=8)
def _lift(p, d, depth):
    return tuple((j,m,tuple(r)) for j,m,r in _root_ladder(p,d,depth))


@lru_cache(maxsize=64)
def _orders(p, limit):
    return tuple(d for d in range(2, limit + 1) if (p-1) % d == 0)


def _try_options(p, g, q, shape, index_cap, cap, excluded):
    """Classes (order, index valuation, shift-adjusted root layers)."""
    yield 1, None, ((0,1,(0,),3),)
    work = storage = 0
    for d in (1, *_orders(p, index_cap)):
        pv = 1
        for v in range(g + 1):
            if d*pv > index_cap:
                break
            if d == 1 and v == 0 or d > 1 and v == g:
                pv *= p
                continue
            a = _index(shape,d,p,v,q,None)
            if a is not None and a < index_cap:
                depth = g-v
                if d > 1 and (d*depth > MAX_ROOTS or
                              d*p.bit_length()*depth*(depth+1)//2 > MAX_LIFT_BITS):
                    raise _Limit  # Bound work and memory before materializing a ladder.
                raw = ((0,p,(1,)),) if d == 1 else _lift(p,d,depth)
                layers = []
                for j,m,roots in raw:
                    work += len(roots)
                    if work > MAX_ROOTS:
                        raise _Limit
                    low = min(_first_base(r,m,shape,excluded) for r in roots)
                    if _cost(low,a,cap) is None:
                        break
                    storage += (len(roots) + 1) * m.bit_length() + low.bit_length()
                    if storage > MAX_LADDER_STORAGE:
                        raise _Limit
                    layers.append((j+v,m,roots,low))
                if layers:
                    yield d, v, tuple(layers)
            pv *= p


def _max_rebates(p,g,q,h,cap,excluded,weights,fixed):
    index_cap = _index_limit(cap)
    if index_cap > MAX_ORDER:
        raise _Limit
    by_base, euler, primality = {}, Fraction(1), {}
    classwork = pairwork = rowwork = tablebits = fermatwork = 0
    for shape in ((2,) if fixed else (2,4)):
        left = tuple(_try_options(p,g,q,shape,index_cap,cap,excluded))
        right = tuple(_try_options(q,h,p,shape,index_cap,cap,excluded))
        for d,v,al in left:
            for e,w,bl in right:
                if v is None and w is None:
                    continue
                classwork += 1
                if classwork > MAX_CLASSES:
                    raise _Limit
                a = _index(shape,lcm(d,e),p,v,q,w)
                if a is None or a >= index_cap:
                    continue
                for i,m,r1,lo1 in al:
                    if _cost(lo1,a,cap) is None:
                        break
                    for j,n,r2,lo2 in bl:
                        pairwork += 1
                        if pairwork > MAX_PAIRS:
                            raise _Limit
                        cost = _cost(max(lo1,lo2),a,cap)
                        if cost is None:
                            break
                        price = weights[0][i] * weights[1][j]
                        if cost >= price:
                            continue
                        mod = m*n
                        inv = pow(m,-1,n)
                        pairwork += len(r1)*len(r2)
                        if pairwork > MAX_PAIRS:
                            raise _Limit
                        for x in r1:
                            for y in r2:
                                base = _first_base(x+m*((y-x)*inv%n),mod,shape,excluded)
                                while True:
                                    rowwork += 1
                                    if rowwork > MAX_ROWS:
                                        raise _Limit
                                    cost = _cost(base,a,cap)
                                    if cost is None or cost >= price:
                                        break
                                    if shape == 4:
                                        euler = max(euler,Fraction(price,cost))
                                        break  # At most one Euler row, monotone in base.
                                    if base not in excluded and not _small_composite(base):
                                        if base not in primality:
                                            bits = base.bit_length()
                                            fermatwork += bits**2
                                            tablebits += bits
                                            if (bits > MAX_FERMAT_BITS or fermatwork > MAX_FERMAT_WORK
                                                    or tablebits > MAX_TABLE_BITS or len(primality) >= MAX_FERMAT_KEYS):
                                                raise _Limit
                                            primality[base] = pow(2,base-1,base) == 1
                                        if primality[base]:
                                            rebate = Fraction(price, cost)
                                            prev = by_base.get(base)
                                            if prev is None or rebate > prev:
                                                size = rebate.numerator.bit_length() + rebate.denominator.bit_length()
                                                if prev is None:
                                                    tablebits += 2 * base.bit_length()
                                                else:
                                                    size -= prev.numerator.bit_length() + prev.denominator.bit_length()
                                                tablebits += size
                                                if tablebits > MAX_TABLE_BITS:
                                                    raise _Limit
                                                by_base[base] = rebate
                                    base += shape*mod
    ordinary = Fraction(1)
    for rebate in by_base.values():
        ordinary *= rebate
        if max(ordinary.numerator.bit_length(),ordinary.denominator.bit_length()) > MAX_PRODUCT_BITS:
            raise _Limit
    return ordinary, euler


def _linear_possible(p,g,q,h,cap,ext,blocks,excluded,weights,Vnum,Vden):
    # Vnum/Vden = weighted total / ordinary rebate / full residual cap.
    # q_E >= 2*M-1 and q_E <= weighted Euler supply / (Vnum/Vden).
    # For fixed i the necessary inequality is monotone in j if wq>=2.
    # It is decreasing in j when wq=1; explicitly scan that case.
    weights_p, weights_q = weights
    qpow = [q**j for j in range(h+1)]
    ppow = p**g
    work = 0
    max_base = max(ext,*blocks,0)
    for i in range(g,-1,-1):
        scale = weights_p[i]*Vden
        def enough(j):
            return Vnum*(2*ppow*qpow[j]-1) <= scale*weights_q[j]
        if len(weights_q) > 1 and weights_q[1] > q:
            if not enough(h):
                ppow //= p
                continue
            low, high = 0, h
            while low < high:
                mid = (low+high)//2
                if enough(mid):
                    high = mid
                else:
                    low = mid+1
        else:
            low = 0
        for j in range(low,h+1):
            m = ppow*qpow[j]
            r = 2*m-1
            minima = max(5,r)
            if minima > max_base:
                break
            work += 1
            if work > MAX_LINEAR_WORK:
                raise _Limit
            hi = min(cap,scale*weights_q[j]//Vnum)
            if minima > hi:
                continue
            if minima <= min(ext,hi):
                return True  # Relax exact linear valuations in exterior.
            mod = 4*m
            for block in blocks:
                if minima > block:
                    continue
                work += 1
                if work > MAX_LINEAR_WORK:
                    raise _Limit
                lo_c, hi_c = (block+hi-1)//hi, block//minima
                first = lo_c + (block*r-lo_c)%mod  # r^2 = 1 mod mod.
                count = max(0,(hi_c-first)//mod+1)
                if count > MAX_COMPLEMENTS:
                    raise _Limit
                for c in range(first,hi_c+1,mod):
                    base, rem = divmod(block,c)
                    if not rem and base not in excluded and not _small_composite(base):
                        if (base+1)%(ppow*p) and (base+1)%(qpow[j]*q):
                            return True
        ppow //= p
    return False


def rejects_joint_lte(p,g,wp,q,h,wq,cap,excluded,exterior,blocks,*,fixed):
    """Return True only if all ordinary and Euler configurations contradict cap."""
    if not (3 <= p <= MAX_TARGET and 3 <= q <= MAX_TARGET and p != q and p%2 and q%2
            and 1 <= g <= MAX_GAP and 1 <= h <= MAX_GAP
            and 1 <= wp <= MAX_WEIGHT and 1 <= wq <= MAX_WEIGHT
            and 1 <= cap and cap.bit_length() <= MAX_CAP_BITS
            and len(excluded) <= MAX_EXCLUDED and p in excluded and q in excluded
            and 0 <= exterior <= cap and len(blocks) <= MAX_BLOCKS
            and all(1 <= b <= cap for b in blocks)
            and p.bit_length()*g*wp + q.bit_length()*h*wq <= MAX_POWER_BITS):
        return False
    try:
        weights = tuple(tuple(pow(t,w*j) for j in range(k+1)) for t,w,k in ((p,wp,g),(q,wq,h)))
        target = weights[0][-1]*weights[1][-1]
        if target <= cap:
            return False
        ordinary, euler = _max_rebates(p,g,q,h,cap,excluded,weights,fixed)
        vnum, vden = target*ordinary.denominator, cap*ordinary.numerator
        if vnum*euler.denominator <= vden*euler.numerator:
            return False
        return fixed or not _linear_possible(p,g,q,h,cap,exterior,blocks,excluded,weights,vnum,vden)
    except _Limit:
        return False
