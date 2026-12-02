"""Finite exact reserve on mandatory ordinary factors, without factoring D."""
from collections import Counter
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from math import gcd, isqrt
from pathlib import Path

# Explicit file location; the checker never loads an LTE module supplied by a receipt.
_spec = spec_from_file_location("_v22_reserve_lte", Path(__file__).resolve().with_name("LTESupply.py"))
if _spec is None or _spec.loader is None:
    raise ImportError("missing V22 supply checker")
_lte = module_from_spec(_spec)
_spec.loader.exec_module(_lte)
_affine_spec = spec_from_file_location("_v22_reserve_affine", Path(__file__).resolve().with_name("AffineDivisor.py"))
if _affine_spec is None or _affine_spec.loader is None:
    raise ImportError("missing V22 affine checker")
_affine = module_from_spec(_affine_spec)
_affine_spec.loader.exec_module(_affine)
_index_exponent, _root_ladder, _progression = _lte._index_exponent, _lte._root_ladder, _lte._progression
_orders, _rebates, _Limit = _lte._orders, _lte._rebates, _lte._Limit
MAX_ORDER, MAX_TARGET, MAX_GAP, MAX_WEIGHT = _lte.MAX_ORDER, _lte.MAX_TARGET, _lte.MAX_GAP, _lte.MAX_WEIGHT


def _floor_log(n, p):
    if n < 1 or p < 2:
        raise NotProved("invalid logarithm domain")
    lo, hi = 0, n.bit_length() // (p.bit_length() - 1) + 1
    while hi - lo > 1:
        mid = (lo + hi)//2
        if p**mid <= n:
            lo = mid
        else:
            hi = mid
    return lo


class NotProved(Exception):
    """An unsupported input or resource cap never constitutes exclusion."""


def iroot(n, k):
    if n < 2 or k == 1:
        return n
    if k >= n.bit_length():
        return 1
    if k == 2:
        return isqrt(n)
    bits = n.bit_length()
    lo, hi = 1 << ((bits-1)//k), 1 << ((bits+k-1)//k)
    # Newton from an upper bound quickly handles giant radicands for small
    # k. For large k the bit bracket is narrow; bisection remains bounded.
    if k <= 64:
        for _ in range(128):
            y = ((k-1)*hi + n//hi**(k-1))//k
            if y >= hi:
                return hi
            hi = y
    while lo + 1 < hi:
        mid = (hi + lo)//2
        if mid**k <= n:
            lo = mid
        else:
            hi = mid
    return lo


def legal_index_v(p, d, shape, cap, cap_base, g):
    # v>g cannot occur; the affordability tail uses only the monotonically
    # growing naked bound a>=d*p^v-1, not monotonicity of exact class minima.
    pv = 1
    amax = _floor_log(cap, cap_base)
    for v in range(g + 1):
        if pv*d - 1 > amax:
            break
        a = _index_exponent(d, pv, p, shape)
        if a is not None and a <= amax:
            yield v, a
        pv *= p


def owner_envelope(p, g, C, H, D, blocks, excluded, w, f):
    if not (3 <= p <= MAX_TARGET and p in excluded and len(excluded) <= 1024
            and 1 <= w <= MAX_WEIGHT and 2 <= f <= 32 and 1 <= g <= MAX_GAP
            and 1 <= H <= C and D <= C and C.bit_length() <= 8192 and 0 < len(blocks) <= 128
            and all(1 < z <= C and z % 2 and z % p for z in blocks)):
        raise NotProved('unsupported target, gap, budget or partition')
    # Verify the ordinary pricing of internal rows in every compatible class.
    # The row proof may overcharge a finite rebate for a composite base as well.
    if p.bit_length() * w * f * g > 300_000:
        raise NotProved('weighted price bit limit')
    by_base, hits = {}, []
    lift_work = 0
    stats = Counter(windows=0, bases=0, complements=0, roots=0)
    orders = _orders(p - 1)
    for d in orders:
        if d % 2 == 0:
            continue
        for v, a in legal_index_v(p, d, 2, C, 3, g):
            if d == 1:
                if v and (2*p+1)**((f-1)*a) < p**(w*f*v):
                    raise NotProved('ramified order-one envelope too weak')
                continue
            if v == g:
                continue
            if d > MAX_ORDER:
                raise NotProved('ordinary order cap')
            rcap = iroot(C, a)
            for j, m, roots in _root_ladder(p, d, g-v):
                stats['roots'] += len(roots)
                lift_work += len(roots) * m.bit_length()
                if stats['roots'] > 50_000 or lift_work > 32_000_000:
                    raise NotProved('ordinary lift work cap')
                weight = p**(w*f*(j+v))
                P = 2*m
                rs = [u if u % 2 else u+m for u in roots]
                ls = [u if u >= 3 else u+P for u in rs]
                low = min(ls)
                if low > rcap:
                    break  # every subsequent lift is a subset of this class
                for beta, E in ((1, f*a-1), (2, (f-1)*a)):
                    if (low.bit_length()-1)*E >= weight.bit_length() or low**E >= weight:
                        continue
                    h = rcap if rcap**E < weight else iroot(weight-1, E)
                    for iz, z in enumerate(blocks):
                        hi = min(h, iroot(z, beta))
                        for u, l in zip(rs, ls):
                            if l > hi:
                                continue
                            n = (hi-l)//P+1
                            lk, hk = (z+hi**beta-1)//hi**beta, z//l**beta
                            k, nk = _progression(lk, hk, z*pow(u, -beta, P)%P, P)
                            stats['windows'] += 1
                            if (stats['windows'] > 25_000 or min(n, nk) > 500
                                    or stats['bases']+stats['complements']+min(n,nk) > 200_000):
                                raise NotProved('divisor/complement window cap')
                            possible = []
                            if n <= nk:
                                stats['bases'] += n
                                possible.extend(r for r in range(l, l+n*P, P) if not z % r**beta)
                            else:
                                stats['complements'] += nk
                                for k1 in range(k, k+nk*P, P):
                                    if z % k1:
                                        continue
                                    r = iroot(z//k1, beta)
                                    if r**beta*k1 == z and l <= r <= hi and r % P == u:
                                        possible.append(r)
                            for r in possible:
                                if r in excluded or (beta == 1 and not z % r**2):
                                    continue
                                factor = Fraction(weight, r**E)
                                by_base[r] = max(by_base.get(r, Fraction(1)), factor)
                                hits.append((d,v,j,beta,iz,r))
                                if len(hits) > 512:
                                    raise NotProved('internal finite rebate cap')
    rebate = Fraction(1)
    for factor in by_base.values():
        rebate *= factor
        if rebate.numerator.bit_length() + rebate.denominator.bit_length() > 262_144:
            raise NotProved('internal rebate product cap')
    return dict(C=C, H=H, g=g, D=D, blocks=blocks, orders=orders, stats=stats,
                hits=hits, excl=excluded, rebate=rebate)


def measure(p, g, C, H, D, blocks, excluded, w, f, *, fixed, full=False, affine=False, return_unit=None, parity=1):
    """Return a reconstruction receipt on proof; do not trust any input floor."""
    env = owner_envelope(p, g, C, H, D, blocks, excluded, w, f)
    C,H,g,D,blocks,excluded,R = (env[k] for k in ('C','H','g','D','blocks','excl','rebate'))
    # Existing replay charges at most one maximum full-power rebate per base.
    # Its complete envelope also allows internal bases: conservatively loosens
    # use on just the exterior rows. Using fixed=True here prices ordinary only.
    try:
        O,_ = _rebates(p,g,C,excluded,w,1,True,p**(w*g),C)
        if O is None:
            raise NotProved('weak or resource-limited exterior rebates')
        limit = _floor_log((H**f * D**(f-1) * R.numerator * O.numerator**f)
                           // (R.denominator * O.denominator**f), p**(w*f))
        if limit >= g:
            raise NotProved('ordinary cap leaves no forced Euler supply')
        env.update(exterior_rebate=O, ordinary_max=limit, euler_min=g-limit)
        env.update(internal_max=_floor_log(H**f * D**(f-1) * R.numerator // R.denominator,
                                           p**(w*f)))
        if fixed:
            return env
        k = g-limit
        if full or affine or return_unit is not None:
            env['nonlinear_full'] = _scaled_nonlinear(env, p, w, f)
            work = [0, 0, 0, 0] if affine or return_unit is not None else None
            if _scaled_linear_possible(p, g, H, D, blocks, excluded, w, f, R, O,
                                       affine=work, return_unit=return_unit, parity=parity):
                raise NotProved('linear Euler case unresolved')
            env['linear'] = 'excluded'
            env['affine_work'] = work
            return env
        checks = []
        total_lifts = lift_work = 0
        for d in env['orders']:
            for v,a in legal_index_v(p,d,4,C,5,g):
                if v >= k:
                    raise NotProved('Euler index may supply the required capacity')
                if d == 1:
                    continue
                if d > MAX_ORDER:
                    raise NotProved('nonlinear Euler order cap')
                for j,M,rs in _root_ladder(p,d,k-v):
                    total_lifts += len(rs)
                    lift_work += len(rs)*M.bit_length()
                    if total_lifts > 50_000 or lift_work > 32_000_000:
                        raise NotProved('nonlinear Euler lift cap')
                    if j == k-v:
                        vals = [u + ((1-u)*pow(M,-1,4)%4)*M for u in rs]
                        low = min(u if u>=5 else u+4*M for u in vals)
                        cap_q = iroot(C, a)
                        if low <= cap_q:
                            raise NotProved('nonlinear Euler root affordable')
                        checks.append((d,v,j,a,len(vals),low.bit_length(),cap_q.bit_length()))
        # The linear Euler slot removes its base from the ordinary mass,
        # either from paid D (internal) or from H (exterior).
        if _scaled_linear_possible(p, g, H, D, blocks, excluded, w, f, R, O):
            raise NotProved('linear Euler case unresolved')
    except _Limit as e:
        raise NotProved('existing LTE kernel resource cap') from e
    env.update(nonlinear_checks=checks, linear='excluded')
    return env


def _scaled_linear_possible(p, g, H, D, blocks, excluded, w, f, R, O, *, affine=None, return_unit=None, parity=1):
    numerator = H**f * D**(f-1) * R.numerator * O.numerator**f
    denominator = R.denominator * O.denominator**f
    budget = numerator // denominator
    qweight = p**(w*f)
    # Enumerate exact j=v_p(q+1), including j=0. Any viable relaxed base
    # means no proof, even if it might subsequently be known composite.
    m = p**g
    work = exterior_checks = fermat_work = 0
    quad = (isqrt(1+8*H*return_unit)-1)//2 if return_unit is not None else H
    for j in range(g, -1, -1):
        if budget == 0:
            break
        modulus = 4*m
        residue = 2*m-1
        deep_mod = modulus*p
        deep_res = 2*m*p-1
        lo = max(5, residue)
        first, _ = _progression(lo, lo+modulus, residue, modulus)
        if first % deep_mod == deep_res:
            first += modulus
        if first <= H//parity and first**f <= budget:
            if return_unit is None:
                return True
            upper = min(H//parity, H//(m//gcd(m,return_unit)), quad, iroot(budget,f))
            r, n = _progression(lo,upper,residue,modulus)
            exterior_checks += n
            if n > 10_000 or exterior_checks > 40_000:
                raise NotProved('exterior Euler return window cap')
            for q in range(r,r+n*modulus,modulus):
                if q in excluded or q % deep_mod == deep_res or D % q == 0 or _lte._small_composite(q):
                    continue
                t = (q+1)//2
                if q*(t//gcd(t,return_unit)) > H:
                    continue
                bits = q.bit_length()
                if bits > 2048:
                    return True
                for a in (2,3,5,7,11,13,17,19,23,29,31):
                    if a >= q:
                        continue
                    fermat_work += bits**2
                    if fermat_work > 160_000_000:
                        raise NotProved('exterior Euler compositeness work cap')
                    if pow(a,q-1,q) != 1:
                        break
                else:
                    return True
        if (lo.bit_length()-1)*(f-1) < budget.bit_length() and lo**(f-1) <= budget:
            hi = min(D, iroot(budget, f-1))
            inv = pow(residue, -1, modulus)
            for block in blocks:
                upper = min(hi, block)
                if upper < lo:
                    continue
                r, direct = _progression(lo, upper, residue, modulus)
                c, complementary = _progression((block+upper-1)//upper, block//lo,
                                                  block*inv % modulus, modulus)
                cost = min(direct, complementary)
                if cost > 500 and affine is not None:
                    qs = _affine.divisors(block, modulus, residue, lo, upper, p, deep_res, affine)
                    if any((block//q) % q and q not in excluded and not _lte._small_composite(q) for q in qs):
                        return True
                    continue
                work += cost
                if cost > 500 or work > 150_000:
                    raise NotProved('linear return window cap')
                if direct <= complementary:
                    pairs = ((q, block//q) for q in range(r, r+direct*modulus, modulus) if block % q == 0)
                else:
                    pairs = ((block//k, k) for k in range(c, c+complementary*modulus, modulus) if block % k == 0)
                for q, k in pairs:
                    if q % deep_mod != deep_res and k % q and q not in excluded and not _lte._small_composite(q):
                        return True
        budget //= qweight
        m //= p
    return False


def _index_at_least(d, p, v, a, c):
    if a >= c:
        return a
    n = d*p**v
    period = n*(4 if n % 2 else 2)
    a += ((c-a+period-1)//period)*period
    return a+period if (a+1) % (n*p) == 0 else a


def _scaled_nonlinear(env, p, w, f):
    g, D, H, C = (env[k] for k in ('g','D','H','C'))
    step_weight = p**(w*f)
    R, O = env['rebate'], env['exterior_rebate']
    numerator = H**f * D**(f-1) * R.numerator * O.numerator**f
    denominator = R.denominator * O.denominator**f
    emin = env['euler_min']
    stats = Counter()
    fermat_work = 0
    def viable(q, block, a, d, v, budget, modulus):
        nonlocal fermat_work
        if q in env['excl'] or _lte._small_composite(q) or (modulus and pow(q,d,modulus*p) == 1):
            return False
        paid, c = 1, 0
        if block:
            while block % q == 0:
                block //= q
                paid *= q
                c += 1
            if not c:
                return False
            a = _index_at_least(d, p, v, a, c)
        if _lte._cost(q, a, min(C,H*paid)) is None or _lte._cost(q, f*a-c, budget) is None:
            return False
        bits = q.bit_length()
        if bits > 512 or fermat_work+bits**2 > 10_000_000:
            return True  # Uncertified compositeness cannot close the case.
        fermat_work += bits**2
        return pow(2,q-1,q) == 1

    for d in env['orders']:
        for v, a in legal_index_v(p,d,4,C,5,g):
            if (d > 1 and v == g) or (d == 1 and v < emin):
                continue
            if d > MAX_ORDER:
                raise NotProved('nonlinear order cap')
            max_q = iroot(C,a)
            stages = _root_ladder(p,d,g-v) if d > 1 else ((0,p,(1,)),)
            scale = denominator * step_weight**(g-v)
            for j,m,roots in stages:
                if j:
                    scale //= step_weight
                stats['roots'] += len(roots)
                stats['lift_work'] += len(roots)*m.bit_length()
                if stats['roots'] > 50_000 or stats['lift_work'] > 32_000_000:
                    raise NotProved('nonlinear lift cap')
                mod, inv4 = 4*m, pow(m,-1,4)
                residues = [r+((1-r)*inv4 % 4)*m for r in roots]
                bases = [r if r >= 5 else r+mod for r in residues]
                if min(bases) > max_q:
                    break
                if j+v < emin:
                    continue
                budget = numerator//scale
                if budget < 1:
                    continue
                ext = min(iroot(budget,f*a), iroot(H,a), max_q)
                interior = min(iroot(budget,(f-1)*a), max_q)
                exact_mod = m if d > 1 else 0
                for r,l in zip(residues,bases):
                    n = max(0,(ext-l)//mod+1)
                    stats['exterior'] += n
                    if n > 500 or stats['exterior'] > 50_000:
                        raise NotProved('nonlinear exterior window cap')
                    if any(viable(q,0,a,d,v,budget,exact_mod) for q in range(l,l+n*mod,mod)):
                        raise NotProved('nonlinear exterior Euler unresolved')
                    for block in env['blocks']:
                        hi = min(interior,block)
                        if hi < l:
                            continue
                        k,nk = _progression((block+hi-1)//hi,block//l,block*pow(r,-1,mod)%mod,mod)
                        nq = (hi-l)//mod+1
                        cost = min(nq,nk)
                        stats['windows'] += 1
                        stats['internal'] += cost
                        if cost > 500 or stats['internal'] > 150_000 or stats['windows'] > 25_000:
                            raise NotProved('nonlinear internal window cap')
                        if nq <= nk:
                            qs = (q for q in range(l,l+nq*mod,mod) if block % q == 0)
                        else:
                            qs = (block//t for t in range(k,k+nk*mod,mod) if block % t == 0)
                        if any(viable(q,block,a,d,v,budget,exact_mod) for q in qs):
                            raise NotProved('nonlinear internal Euler unresolved')
    return stats


def rejects_reserve(p, g, C, H, D, blocks, excluded, w, f, *, fixed, full=False, affine=False, return_unit=None, parity=1):
    try:
        measure(p, g, C, H, D, blocks, excluded, w, f, fixed=fixed,
                full=full, affine=affine, return_unit=return_unit, parity=parity)
        return True
    except (NotProved, _Limit, _affine.Limit):
        return False
