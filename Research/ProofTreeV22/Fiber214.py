"""On pinned 11x4.f214 any Euler row is exterior linear and returns at least 128.

Run from repository root: python -B Research/ProofTreeV22/Fiber214.py
This excludes a return range, not a complete first fibre, key, or shard.
"""
import json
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


def clr(t, m, s):
    return t + m * ((1 - t) * pow(m, -1, s) % s)


def main():
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    start = process_time()
    query = Frontier.open_queries()['11x4.f214']
    seed = query.seed()
    assert seed == 'V22SEED1\nbound 2400\nexact 11 4\nexact 3221 214\nban 7\nban 19\n'
    B,state = _seed(seed)
    a = _arithmetic(state)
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
    record = json.loads((HERE / "Results.json").read_bytes())["scoped_replays"]["11x4.f214"]
    assert (record["replay"], record["euler_exponent"], record["exterior_to_D"], record["minimum_actual_return"]) == (
        "Fiber214.py", 1, True, i+1)
    print(f'11x4.f214: any Euler component is exterior linear and v_{p}(sigma(q))>{i}')
    print('Nonlinear last lifted stages (order, minimum exponent, first unaffordable depth):',nonlinear)
    print('Internal linear progression pairs (index, direct, complementary):',internal)
    print('Exterior square premium:',P,'rigorous compositeness witnesses:',exact,'remaining W: 0')
    print('CPU seconds:',process_time()-start)

if __name__=='__main__':
    main()
