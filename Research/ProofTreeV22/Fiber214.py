"""Exact complete proof of the pinned (11,4) first fiber v_3221=214.

Run from repository root: python -I -S -B Research/ProofTreeV22/Fiber214.py.
The final single-emitter census follows the independent Euler restriction.
"""
from collections import Counter
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import sys
from time import process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import Frontier
from Verify import _arithmetic, _block_partition, _prime, _seed, _split_completion, _vp
from LTESupply import _cost, _first_base, _orders, _root_ladder
from LTEReserve import iroot


def proven_composite(n):
    # Strong probable-prime tests are used only in the witness direction.
    if n < 2**64:
        return not _prime(n)
    d = n-1
    s = (d & -d).bit_length()-1
    d >>= s
    for a in (2, 3, 5, 7, 11, 13, 17):
        x = pow(a, d, n)
        if x == 1 or x == n-1:
            continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1:
                break
        else:
            return True
    return False


def ordinary_bank(p, g, cap, X, S, exact, bans):
    # For ordinary rows, a+1 is odd. If p divides it and the order
    # is one, the base is >=p+1; if the order is >1, a+1>=3p.
    assert (p+1)**(p-1) > cap and 3**(3*p-1) > cap
    excluded = set(exact) | set(bans)
    powers = [p**(4*j) for j in range(g+1)]
    bank = {}
    for d in _orders(p-1):
        a = d-1
        if d == 1 or d%2 == 0 or _cost(3, a, cap) is None:
            continue
        assert a >= 4  # Then any strict rebate has base r < p^j.
        for j,m,roots in _root_ladder(p,d,g):
            first = [_first_base(r,m,2,excluded) for r in roots]
            if _cost(min(first),a,cap) is None:
                break
            for r in first:
                v = r**a
                if v >= powers[j] or v > cap:
                    continue
                assert r < m  # At most one eligible base per residue.
                if r in excluded or proven_composite(r):
                    continue
                sig = (r**d-1)//(r-1)
                if any(sig % q == 0 for q in bans):
                    continue
                if any(_vp(S,q)[0]+_vp(sig,q)[0] > e for q,e in exact.items()):
                    continue
                if S*sig > 2*X*v:
                    continue
                z = powers[j].bit_length()-v.bit_length()
                z += powers[j] > v<<z
                table = bank.setdefault(r,{})
                table[j] = max(table.get(j,0),z)
    f = [0]*(g+1)
    for table in bank.values():
        w = f[:]
        for j,z in table.items():
            for k in range(j,g+1):
                w[k]=max(w[k],f[k-j]+z)
        f=w
    return f


def zero_return_families(p, C, D, state, minimum_euler):
    # Each row is mandatory; affordable lower ordinary exponents either
    # conflict with a ban or force the distinct named ordinary satellites.
    families = (
        (5, 2, 2, {}),
        (18061, 1, 10, {4: (1385484666361,)}),
        (49439681, 1, 6, {4: (1811, 672641, 162601, 23623121)}),
        (1957650063931, 1, 6, {4: (41,)}),
    )
    assert 3**(3*p-1)>C and (p+1)**(p-1)>C
    seen = set(dict(state.exact)) | state.ban
    result = 1
    for r, valuation, tail, branches in families:
        assert _vp(D,r)[0] == valuation and r not in seen
        seen.add(r)
        options, legal = [r**tail], set()
        for h in range(max(2,(valuation+1)//2*2),tail,2):
            sig = (r**(h+1)-1)//(r-1)
            if any(sig%b==0 for b in state.ban):
                continue
            legal.add(h)
            children = branches[h]
            for q in children:
                assert q not in seen and sig%q==0
                seen.add(q)
            options.append(r**h * prod(q*q for q in children))
        assert legal==branches.keys()
        for q in (r, *(q for children in branches.values() for q in children)):
            assert _prime(q) and q<minimum_euler and q%p
            order = next(k for k in range(1,p) if pow(q,k,p)==1)
            # Odd legal index cannot contain an even order; a positive odd
            # order would require at least this unaffordable exponent.
            assert order>1 and (order%2==0 or q**(order-1)>C)
        result *= min(options)
    named = prod(q**_vp(D,q)[0] for q in seen - set(dict(state.exact)))
    return result, named


def clr(t, m, s):
    return t + m * ((1 - t) * pow(m, -1, s) % s)


def certify(B, state, a):
    if not __debug__:
        raise ValueError("run with assertions enabled")
    if not (B==10**2400 and state.exact==((11,4),(3221,214)) and not state.present and state.ban=={7,19}):
        raise ValueError('fiber-214 requires its exact pinned first-fiber seed')
    start = process_time()
    X,D,S = a.x,a.d,a.sigma
    C,H,U = B//X,B//(X*D),X//gcd(X,S)
    p,i = 3221,127
    g = 214-_vp(S,p)[0]
    assert g == 213
    m = p**i
    Q = 2*m-1

    # Every eligible nonlinear index is 2 mod 4 and not divisible by p.
    # Hence q's order d modulo p must divide p-1, with d>1 and 4∤d;
    # at actual return i, q lies in a primitive lifted root class mod p^i.
    assert 5**(p-1)>C
    nonlinear = []
    for d in _orders(p-1)[1:]:
        if d%4 == 0:
            continue
        h = max(5, (d if d%2 == 0 else 2*d)-1)
        if 5**h>C:
            continue
        hi=iroot(C,h)
        for depth,step,rr in _root_ladder(p,d,i):
            lo=min(v if v>=5 else v+4*step for v in (clr(r,step,4) for r in rr))
            if lo>hi:
                nonlinear.append((d,h,depth))
                break
        else:
            raise AssertionError(('affordable nonlinear root',d,h))

    # With ordinary return J=g-i, the product of all nonfixed ordinary
    # inputs is at least p^(4J)/2^f[J]. This bound uses each rebate owner once.
    f = ordinary_bank(p,g,C,X,S,dict(state.exact),state.ban)
    def power_cap(i):
        k=g-i
        return (C<<f[k])//p**(4*k)
    K=power_cap(i)
    cutoff=max(depth for _,_,depth in nonlinear)
    assert cutoff==94
    assert all(power_cap(k)==0 for k in range(cutoff))
    assert all(power_cap(k)<max(5,2*p**k-1) for k in range(i))

    # Linear q^1 is bounded by K whether inside or outside D. For the internal
    # case, q is not any ramified index prime since Q>215. A divisor of Phi_l(p)
    # then has exact order l and q=1 mod l. The only 11-row exterior factor
    # is 5, ruled out by Q>215.
    z5=(p**5-1)//(p-1)
    z43=(p**43-1)//(p-1)
    z215=(p**215-1)//((p**43-1)*(p**5-1)//(p-1))
    assert D==5*prod(_vp(z,11)[1] for z in (z5,z43,z215)) and Q>215
    internal=[]
    for k in range(i,g+1):
        pk=p**k
        for n,z in ((5,z5),(43,z43),(215,z215)):
            z=_vp(z,11)[1]
            s=lcm(n,4)
            mod=s*pk
            r=clr(pk-1,pk,s)
            assert r>=2*pk-1
            hi=min(z,power_cap(k))
            low_complement=z*pow(r,-1,mod)%mod or mod
            assert r>hi or r*low_complement>z
            if k==i:
                internal.append((n,max(0,(hi-r)//mod+1),max(0,(z//r-low_complement)//mod+1)))

    # Exterior: parity witnesses are disjoint across the square-completion
    # blocks, but may overlap W, so the caps are intersected, not multiplied.
    named=[5,18061,49439681,1957650063931]
    assert all(_prime(r) for r in named)
    P=_split_completion(_block_partition(state,a),named,200000)
    assert P==69922484233266241354129023369604671
    upper=min(K,H//P,H//(m//gcd(m,U)),(isqrt(1+8*H*U)-1)//2)
    count=max(0,(upper-Q)//(4*m)+1)
    assert count==312
    exact=0
    for q in range(Q,Q+4*m*count,4*m):
        t=(q+1)//2
        if t%(p*m)==0 or D%q==0 or q*(t//gcd(t,U))>H:
            continue
        exact+=1
        assert proven_composite(q), ('uncertified exterior compositeness',q)
    assert exact==312

    # These mandatory inputs have zero return so the valuation bank did not
    # already buy them. Multiply the two naked-input lower bounds, not D.
    ordinary, named_support = zero_return_families(p,C,D,state,2*p**(i+1)-1)
    def relaxed(k):
        m=p**k
        return max(0,(power_cap(k)//ordinary-(2*m-1))//(4*m)+1)
    next_i=141
    assert all(relaxed(k)==0 for k in range(i+1,next_i)) and relaxed(next_i)==5729286
    cells = emitter_replay(p,g,C,D,ordinary,f,named_support)
    return dict(minimum_euler_return=next_i, nonlinear=nonlinear, internal=internal,
                fermat_composites=exact, emitter_location_cells=cells, cpu_seconds=process_time()-start)


def emitter_replay(p,g,C,D,ordinary,bank,named):
    """Exclude every possible emitter of a remaining exterior Euler prime."""
    assert __debug__ and (p,g)==(3221,213) and ordinary%named==0
    H=C//D
    premium=ordinary//named  # Numerical lower bound; not a claim that this divides N.
    w=p**215
    phi5=(p**5-1)//(p-1)
    phi43=(p**43-1)//(p-1)
    phi215, rem=divmod(w-1,(p**43-1)*phi5)
    assert rem==0
    raw=((5,5*_vp(phi5,11)[1]), (43,_vp(phi43,11)[1]), (215,_vp(phi215,11)[1]))
    blocks=tuple((n,z//gcd(z,named)) for n,z in raw if z//gcd(z,named)>1)
    assert prod(z for _,z in raw)==D and prod(z for _,z in blocks)*named==D
    assert all(gcd(z,y)==1 for i,(_,z) in enumerate(raw) for _,y in raw[:i])
    # After peeling the named factor 5, all p-index exceptions are absent;
    # remaining prime divisors of Phi_n(p) have exact order n modulo the base.
    assert named%5==0 and all(gcd(z,named*n*p)==1 for n,z in blocks)
    assert 3**(3*p-1)>C and (p+1)**(p-1)>C
    lifts={d:{b:(m,rr) for b,m,rr in _root_ladder(p,d,g-141)}
           for d in _orders(p-1) if d>1 and d%2 and 3**(d-1)<=C}
    locations=Counter()
    for i in range(141,g+1):
        m=p**i
        q0=2*m-1
        j=g-i
        if q0>H:
            continue
        # q is exterior and exponent one, so exactly one ordinary component
        # emits q. For a zero-target emitter, do not charge the named families.
        if 2*q0**2*p**(4*j)<=3*(C<<bank[j]):
            v0=(2*q0**2+3*H-1)//(3*H)
            assert v0>max(z for n,z in raw if n!=215)
            # GeneralizedBackEdge (1): t > Z/[max(1,W/q)*(W/Z+4)].
            # The lower bound on q*t is monotone in q; W satisfies all
            # divisibilities for any paid support r^c in the one remaining block.
            assert (w-1)%raw[-1][1]==0 and w%(m*p)==0
            assert D*q0*m*min(w,q0)>=C*w*(w//m+4)
        for b in range(1,j+1):
            k=j-b
            pb=p**b
            # The emitter r^h, other positive-return inputs, Euler input,
            # and chosen zero-return families have globally disjoint supports.
            A=(C<<bank[k])//(q0*p**(4*k)*ordinary)
            F=(2*q0*pb+2)//3
            if A<F:
                continue
            # Here D/named may be combined with the named ordinary families;
            # use the emitter's top-up r^(h-c) over its prepaid r^c, c=v_r(D).
            V=(2*q0**2*pb*premium+3*H-1)//(3*H)
            T=H//(q0*premium)
            assert V>1, 'an exterior ordinary emitter is not excluded'
            for n,block in blocks:
                if block<V:
                    continue
                locations[n]+=1
                for d,table in lifts.items():
                    if (2*n+1)**(d-1)>A:
                        continue
                    mod,rr=table[b]
                    M=2*n*mod
                    rr=tuple(clr(r,mod,2*n) for r in rr)
                    low=min(rr)
                    assert low>=2*n+1
                    h=d-1
                    while low**h<=A:
                        for c in range(1,h+1):
                            l=max(iroot(V-1,c)+1,iroot(F-1,h)+1)
                            u=min(iroot(block,c),iroot(A,h),iroot(T,h-c) if h!=c else block)
                            if u<l:
                                continue
                            for r in rr:
                                first=l+(r-l)%M
                                if first>u:
                                    continue
                                complement=block*pow(r,-c,M)%M or M
                                assert first**c*complement>block, ('unresolved progression',i,b,n,d,h,c)
                        h+=2*d
    assert locations=={215:757}
    return locations[215]


if __name__=='__main__':
    seed=Frontier.open_queries()['11x4.f214'].seed()
    bound,state=_seed(seed)
    print('PROVED 11x4.f214:',certify(bound,state,_arithmetic(state)))
