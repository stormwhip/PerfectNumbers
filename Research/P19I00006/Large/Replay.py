"""Cold replay of canonical (19,18), t>=30: arithmetic and forest exclusions."""
import argparse
from functools import cache
import gzip
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path[:0] = [str(HERE), str(RESEARCH/'ProofTreeV22')]
from BigPrime import load_registry, prime64
from Price import B, Q, Q_MINUS_ONE, exceptions, g
# The same proof checker is already scoped-independent and has its own
# arithmetic, primality, graph, ban, and dual-forest checks.
from importlib.util import module_from_spec, spec_from_file_location
_forest_spec = spec_from_file_location('_p19_forest_replay', HERE.parent/'Small/Replay.py')
_forest = module_from_spec(_forest_spec)
_forest_spec.loader.exec_module(_forest)


def factored(n, factors):
    assert all(prime64(p) and e>0 for p,e in factors.items())
    assert prod(p**e for p,e in factors.items()) == n


def pocklington(n, factors):
    factored(n-1, factors)
    for p in factors:
        assert any(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
                   for a in range(2,100))


def no_ordinary_supply(p):
    # If p's order modulo Q divides an affordable ordinary index, it is
    # an odd divisor of Q-1 in this range. Order one is checked separately.
    assert p%Q != 1
    assert all(pow(p,d,Q)!=1 for d in range(3, 5040, 2) if (Q-1)%d==0)
    assert 3**5039 > B


def zero_forest_36(D):
    path=HERE/'P19f36.zero-forest.json.gz'
    book=json.loads(gzip.decompress(path.read_bytes()))
    assert set(book)=={'t','roots','edges','bad','head','ec','pock'}
    assert book['t']==36 and book['bad']==[]
    roots=book['roots']
    assert roots==[57584685673,3247740871027]
    parent=dict(book['edges'])
    nodes=set(roots)|set(parent)
    assert len(parent)==len(book['edges']) and len(nodes)==len(parent)+len(roots)
    assert set(book['ec']).isdisjoint(book['pock'])

    @cache
    def prime(p):
        if p<2**64:
            return prime64(p)
        key=str(p)
        if key in book['ec']:
            return _forest.certify_ecpp(p,book['ec'][key])
        F,seen=1,set()
        for r,e,a in book['pock'][key]:
            assert r not in seen and 2<=r<p and 1<=e<=p.bit_length() and 1<a<p
            assert prime(r) and pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//r,p)-1,p)==1
            F*=r**e
            seen.add(r)
        return (p-1)%F==0 and F*F>p

    kids={p:[] for p in nodes}
    for p in nodes:
        assert 2<p<2*Q**5-1 and p not in {19,Q} and prime(p)
        no_ordinary_supply(p)
        if p in roots:
            assert D%p==0 and D%p**2!=0
        else:
            assert D%p!=0 and parent[p] in nodes
            kids[parent[p]].append(p)
        seen=set()
        v=p
        while v not in roots:
            assert v not in seen
            seen.add(v)
            v=parent[v]

    @cache
    def price(p,need):
        best=B+1
        m=p**(need+need%2)
        while m<best:
            s=(p*m-1)//(p-1)
            cost=m
            for z in kids[p]:
                c=0
                while s%z==0:
                    s//=z
                    c+=1
                if c:
                    cost*=price(z,c)
                if cost>=best:
                    break
            best=min(cost,best)
            m*=p*p
        return best

    K=prod(price(p,1) for p in roots)
    assert 10**232<=K<10**233 and K%prod(roots)==0
    return K, K//prod(roots), len(parent)


def windows_36():
    t=36
    X=19**18*Q**t
    D=(Q**(t+1)-1)//(Q-1)
    assert D%2==1 and D%Q==1 and D%19!=0
    roots=(57584685673,3247740871027)
    for p in roots:
        assert prime64(p) and p<Q and D%p==0 and D%p**2!=0
        no_ordinary_supply(p)
    P=prod(roots)
    cap=t-1
    assert X*5*Q**(2*cap)>B
    inner,outer={},{}
    for i in range(1,cap+1):
        M=Q**i
        R=2*M-1
        # Both roots must be ordinary since R>Q; square their cost only
        # when using the Q-price bound, and only charge the extra factor P
        # over D when using the exterior bound.
        if X*R*P**2*Q**(2*(cap-i))>B:
            continue
        comp=D//P
        assert (-comp%M)>0
        if R*(-comp%M)<=comp:
            a=1
            while X*R**a<=B:
                inner.setdefault(a,[]).append(i)
                a+=4
        a=1
        while X*D*P*R**a<=B:
            outer.setdefault(a,[]).append(i)
            a+=4
    assert inner=={1:list(range(5,18)),5:list(range(5,14)),9:list(range(5,8)),13:[5]}
    assert outer=={1:list(range(5,31)),5:[5,6]}
    # For exterior alpha=1, some ordinary exterior-to-X row u^h must
    # supply r_E; its size is greater than 2*r_E/3. The LCM of X*D*r_E
    # with u^h divides N, so gcd(D,u^h) exceeds 2*X*D*r_E^2/(3*B).
    overlap={}
    repeated=[]
    for i in outer[1]:
        R=2*Q**i-1
        num,den=2*X*D*R*R,3*B
        if num<=den:
            continue
        f=len(str(num//den))-1
        assert num>=den*10**f
        overlap[i]=f
        # If v_u(D)=1 then gcd(D,u^h)=u and u^h contributes at
        # least another u beyond D, already unaffordable in these windows.
        if X*D*R*num>=B*den:
            repeated.append(i)
    assert list(overlap)==list(range(16,31)) and repeated==list(range(21,31))
    print(json.dumps({'t':t,'status':'OPEN','necessary_internal_euler_windows':inner,
                      'necessary_exterior_euler_windows':outer,
                      'exterior_linear_supplier_overlap_strict_floor10':overlap,
                      'exterior_linear_supplier_needs_square_divisor_in_D':repeated}))


def prove_40(data):
    t=40
    X=19**18*Q**t
    D=(Q**(t+1)-1)//(Q-1)
    assert D%2==1 and D%Q==1 and D%19!=0
    family={int(p):ss for p,ss in data['sigma_square_primes'].items()}
    aux=data['sigma_83_fourth_prime']
    assert set(family)=={83,86272283,139054888204987}
    small=[19,Q,aux,*family,*(s for ss in family.values() for s in ss)]
    assert len(small)==len(set(small)) and max(x for x in small if x!=Q)<Q
    for p in small[2:]:
        assert prime64(p)
        no_ordinary_supply(p)
    assert (83**5-1)//82%aux==0 and D%aux!=0
    K=F=1
    for p,ss in family.items():
        assert p%4==3 and D%p==0 and D%p**2!=0
        assert (p*p+p+1)%prod(ss)==0 and all(D%s!=0 for s in ss)
        # This argument for i>=1 uses r_E>=2Q-1>every named prime.
        # At i=0 the unadorned Q price already rejects the branch.
        c2=p*p*prod(s*s for s in ss)
        c=min(c2,p**4) if p!=83 else min(c2,p**4*aux**2,p**6)
        # K counts the full named ordinary powers disjoint from Q suppliers;
        # F counts only their part beyond D, for an exterior linear Euler row.
        K*=c
        F*=c//p
    cap=t-1
    def lower(i):
        return max(5,2*Q**i-1)
    assert X*5*Q**(2*cap)>B
    live=[i for i in range(1,cap+1) if X*K*lower(i)*Q**(2*(cap-i))<=B]
    lo=data['minimum_linear_return']
    assert lo==20 and live==list(range(lo,cap+1))
    M=Q**lo
    assert X*D*F*(2*M-1)>B and X*(2*M-1)**5>B
    assert (2*M-1)*(-D%M)>D
    print(json.dumps({'t':t,'status':'PROVED','whole_fiber':True,
                      'price_excludes_linear_valuations':list(range(lo)),
                      'exterior_and_internal_closed_for_capped_range':[lo,cap]}))


def prove_42(data):
    t=42
    X=19**18 * Q**t
    D=(Q**(t+1)-1)//(Q-1)
    assert D%2==1 and D%Q==1 and D%19!=0
    cap=t-1
    # r Euler, i=min(cap,v_Q(r+1)); odd r >= 2*Q^i-1 and r>=5.
    def lower(i):
        return max(5,2*Q**i-1)
    live=[i for i in range(cap+1) if X*lower(i)*Q**(2*(cap-i))<=B]
    M=Q**data['minimum_linear_return']
    assert live==list(range(21,cap+1)) and M==Q**21
    # No exterior Euler prime (D and X are already compulsory), and no
    # nonlinear Euler exponent (the naked Euler power already exceeds B).
    assert X*D*lower(21)>B and X*lower(21)**5>B
    # An internal Euler r congruent to -1 mod M would force an odd integral
    # complement s=D/r congruent to -D mod M. Even its least positive residue
    # exceeds the inclusive size cap D/(2M-1); primality is not needed here.
    assert (2*M-1)*(-D%M)>D
    print(json.dumps({'t':t,'status':'PROVED','whole_fiber':True,
                      'price_excludes_linear_valuations':list(range(21)),
                      'exterior_and_internal_closed_for_capped_range':[21,cap]}))


def main():
    assert __debug__, 'assertions are required'
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', type=int, choices=(30,33,36,37,38,40,42))
    only=parser.parse_args().only
    data = json.loads((HERE/'Certificate.json').read_text(encoding='ascii'))
    assert data['bound_exponent']==2400 and data['key']==[19,18] and data['pivot']==Q
    assert prime64(19) and Q==(19**19-1)//18
    assert load_registry(RESEARCH/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    assert {int(p):e for p,e in data['q_minus_one'].items()}==Q_MINUS_ONE
    factored(Q-1,Q_MINUS_ONE)
    assert pow(g(),Q-1,Q)==1
    assert exceptions(41)==() and exceptions(41,atom=True)==()
    assert data['fixed_euler']==[33,37] and Q%4==1
    for t in data['fixed_euler']:
        if only not in (None,t):
            continue
        assert t%4==1
        S = (Q**(t+1)-1)//(Q-1)
        assert S%Q==1 and S%4==2
        # The fixed rows supplying Q are exactly sigma(19^18)=Q and
        # sigma(Q^t) coprime to Q. An exact t forces ordinary supply t-1.
        L = 19**18 * Q**(t+2*(t-1))
        if t==37:
            assert L>B
            print(json.dumps({'t':t,'status':'PROVED','whole_fiber':True,'strict_decimal_floor':len(str(L))-1}))
            continue
        d = data['t33']
        r, fixed, s2 = d['split_prime'], d['root_primes'], d['sigma_square_primes']
        pocklington(r,{int(p):e for p,e in d['split_n_minus_one'].items()})
        assert all(prime64(p) for p in set(fixed+s2)-{r})
        assert r in fixed and len(set(fixed+s2))==len(fixed+s2)
        assert set(fixed+s2).isdisjoint({19,Q})
        for p in fixed+s2:
            no_ordinary_supply(p)
        assert (S//2)%prod(fixed)==0 and (r*r+r+1)%prod(s2)==0
        # These are ordinary, mandatory, zero-Q-supply factors, distinct
        # from one another and from the prefix; none pays the Q price.
        L *= prod(p*p for p in fixed)
        left, right = L*r*r, L*prod(p*p for p in s2)
        assert left>B and right>B
        print(json.dumps({'t':t,'status':'PROVED','whole_fiber':True,
                          'strict_decimal_floors':[len(str(left))-1,len(str(right))-1]}))
    if only in (None,40):
        prove_40(data['t40'])
    if only in (None,42):
        prove_42(data['t42'])
    for t in (30,38):
        if only in (None,t):
            _forest.verify_forest(HERE/f'P19f{t}.forest.json.gz',t)
    if only in (None,36):
        windows_36()
    if only is None:
        print(json.dumps({'newly_closed':[30,33,37,38,40,42], 'OPEN_t_ge_30':[36]}))


if __name__=='__main__':
    main()
