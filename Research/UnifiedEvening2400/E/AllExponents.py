"""A single congruence on m covering EVERY 680<=s<=856, independently of q primality."""
from math import gcd,isqrt,prod
from collections import Counter
if not __debug__:raise RuntimeError('Run without -O')
ps=[p for p in range(5,150) if all(p%d for d in range(2,isqrt(p)+1))]

def explain(m,s):
    # use only valid field exclusions: no root order; or true factor 5..149 of q.
    if any((2*m*pow(3,s,l)-1)%l==0 for l in ps):return 'composite'
    if all((m*pow(3,s,l)-1)%l for l in ps):return 'no-order'
    return 'open'

def make():
    # Certified assignment, first solve among harmless roots for proper subgroups,
    # then handle primitive-root moduli using a small greedy covering search.
    M=6;m=1; active=[]; safe=[]; bad=[]
    for l in ps:
        z=1; orb=[]
        while z not in orb:orb.append(z);z=z*3%l
        outside=[a for a in range(1,l) if pow(a,-1,l) not in orb]
        if outside:safe.append((l,outside))
        else:active.append(l)
    # The obligations are all lengths where some small prime can divide q-1.
    # For safe moduli choose a unit outside the reciprocal subgroup to cover them.
    domain=set(range(680,857)); removed=set(); residues={}
    for l in active:residues[l]=1
    obligations={s for s in domain if any(pow(3,s,l)==1 for l in active)}
    # Greedy largest newly hit subset; if no remaining gain reserve the rest.
    while safe:
        best=max((len({s for s in obligations-removed if (2*a*pow(3,s,l)-1)%l==0}),-l,-a) for l,vals in safe for a in vals)
        n,l,a=best[0],-best[1],-best[2]
        residues[l]=a;safe=[t for t in safe if t[0]!=l]
        removed.update(s for s in domain if (2*a*pow(3,s,l)-1)%l==0)
    left=sorted(obligations-removed)
    # Cover each leftover s by a divisor >149 (all units, no prescribed divisor of m).
    ell=151
    for s in left:
        while any(ell%d==0 for d in range(2,isqrt(ell)+1)):ell+=2
        residues[ell]=pow(2*pow(3,s,ell),-1,ell);ell+=2
    for l,a in sorted(residues.items()):
        assert 0<a<l and gcd(l,M)==1
        m+=M*((a-m)*pow(M,-1,l)%l); M*=l
    assert 0<m<M and m%6==1 and gcd(m,M)==1
    kinds=Counter()
    for s in domain:
        q=2*m*3**s-1;eff=next((l for l in residues if q%l==0),0)
        if eff:
            assert 1<eff<2*3**680-1
            kinds['composite']+=1
        else:
            assert gcd(m*3**s-1,prod(ps))==1
            kinds['no-order']+=1
    # Freeze one small-prime composite witness per covered exponent only;
    # other prime coordinates can vary independently, subject to the no-order rows.
    witness={s:next((l for l in sorted(residues) if (2*m*pow(3,s,l)-1)%l==0),0) for s in domain}
    D={s for s in domain if not witness[s]}; fixed=set(witness.values())-{0}
    allowed={l:({a} if l in fixed else {v for v in range(1,l) if all((v*pow(3,s,l)-1)%l for s in D)}) for l,a in residues.items()}
    assert all(residues[l] in vals for l,vals in allowed.items())
    assert all(all((v*pow(3,s,l)-1)%l for v in vals for s in D) for l,vals in allowed.items() if l in ps)
    assert all(len(allowed[witness[s]])==1 for s in domain-D)
    count=prod(map(len,allowed.values()))
    assert (len(fixed),len(D),len(left),count)==(14,18,0,6572664389079941374658163087360000)
    print('all-s product classes:',count,'fixed witness primes',sorted(fixed),'order-only exponents',sorted(D))
    # Independently improved rectangle: use only five fixed small coordinates.
    F={5:1,7:1,11:2,13:7,73:4}
    D2={s for s in domain if all((2*a*pow(3,s,l)-1)%l for l,a in F.items())}
    O={l:(({F[l]} if l in F else set(range(1,l)))-{pow(3,-s,l) for s in D2}) for l in ps}
    assert all(O[l]=={v} for l,v in F.items())
    assert all(any((2*F[l]*pow(3,s,l)-1)%l==0 for l in F) for s in domain-D2)
    assert all(all((a*pow(3,s,l)-1)%l for a in S for s in D2) for l,S in O.items())
    assert len(D2)==35 and prod(map(len,O.values()))==4138785124105102835048892856661911755816960000
    print('five-fixed rectangle',prod(map(len,O.values())),'order rows',len(D2),'composite rows',len(domain-D2))
    print('mod m=',m,'modulus=',M,'modulus digits',len(str(M)))
    print('initial obligations',len(obligations),'extra primes',len(left),'s',left,'labels',dict(kinds))
    print('residues',sorted(residues.items()))
    return m,M,kinds

if __name__=='__main__':make()
