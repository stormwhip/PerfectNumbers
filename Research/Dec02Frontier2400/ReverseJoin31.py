"""Exact two-list CRT on either cofactor or emitter. All pruning uses necessary residues."""
from bisect import bisect_left, bisect_right
from math import gcd, prod


def join(Z, ell, target_power, other_power, lower, upper, primes, list_cap=4_000_000, cost_cap=80_000_000):
    if lower > upper:
        return dict(groups=[], extra=[], candidates=0, tested=0, excluded=True)
    opts = []
    for t in primes:
        if t == ell or Z % t == 0:
            continue
        d = gcd(t - 1, other_power)
        if d <= 1:
            continue
        k = (t - 1)//d
        ok = [x for x in range(1,t) if pow(Z * pow(x, -target_power, t) % t, k, t) == 1]
        if not ok:
            return dict(groups=[], extra=[t], candidates=0, tested=0, excluded=True)
        if len(ok) != t-1:
            opts.append((t, ok))
    groups = [[(2*ell, [1])], []]
    sizes = [1, 1]
    mod = 2*ell
    width = upper-lower+1
    while opts:
        pairs = [(max(sizes[1-i], sizes[i]*len(allowed)) + sizes[0]*sizes[1]*len(allowed)*width//(mod*t), t, i, allowed)
                 for t,allowed in opts for i in (0,1) if sizes[i]*len(allowed) <= list_cap]
        if not pairs:
            break
        score,t,i,allowed = min(pairs)
        if mod >= upper and score >= max(sizes) + sizes[0]*sizes[1]*width//mod:
            break
        groups[i].append((t,allowed))
        sizes[i] *= len(allowed)
        mod *= t
        opts.remove((t,allowed))
    estimate = prod(sizes)*width//mod
    if mod < upper or estimate > cost_cap or not groups[1]:
        return dict(excluded=False, reason='budget', projected_pairs=estimate, sizes=sizes, modulus=str(mod))
    def residues(group):
        M=1
        rs=[0]
        for t,allowed in group:
            inv=pow(M,-1,t)
            rs=[r + M*((x-r)*inv % t) for r in rs for x in allowed]
            M*=t
        return M,rs
    m1,xs=residues(groups[0]); m2,ys=residues(groups[1]); assert m1*m2 == mod
    w1=m2*pow(m2,-1,m1); w2=m1*pow(m1,-1,m2)
    yvals=sorted(y*w2%mod for y in ys)
    extra=[(t,set(allowed)) for t,allowed in sorted(opts, key=lambda p:len(p[1])/p[0])[:10]]
    count=tested=0
    for x in xs:
        x=x*w1%mod
        for shift in (0, mod):
            i=bisect_left(yvals,lower-x+shift); j=bisect_right(yvals,upper-x+shift)
            count+=j-i
            for idx in range(i,j):
                val=x+yvals[idx]-shift
                if not all(val%t in allowed for t,allowed in extra):
                    continue
                tested+=1
                d=val**target_power
                if Z % d == 0:
                    # Even if the other side is not a proper power, emit a
                    # witness for independent inspection rather than mark PASS.
                    return dict(excluded=False, reason='divisor', divisor=str(val), target_power=target_power)
    return dict(excluded=True, groups=[[t for t,_ in group] for group in groups], extra=[t for t,_ in extra], candidates=count, tested=tested)
