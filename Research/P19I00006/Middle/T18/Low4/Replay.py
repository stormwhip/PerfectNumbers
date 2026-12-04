"""Cold replay for exact (19,18), t=18, v(682621057)=4."""
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[3]
sys.path[:0]=[str(R/'ProofTreeV22'),str(R/'Nov25/Compose')]
from BigPrime import certify_ecpp,load_registry,prime64
import Compose as C

Q,S,A=109912203092239643840221,682621057,217129446082437846693443687448458501
B=10**2400
ROWS=[(19,18),(Q,18),(S,4)]
EXPECTED=(1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21)
FORESTS=(5,6,8,10,12,13,14,16,17,18,20,21)
DIGEST='75c5c949127ff28b16efd8375914f76767ebcfb5483b6b498843047228661caa'
DAUGHTERS={
    1:(11737995787784508957370725886499, tuple(range(2,23,2)), (2,4,6,8,12,14,16,18,20,22),
       'c507d4a18697a0c380dd250fd942d2b6cfb334cb1c93e685f0399b76a6e65ba4'),
    2:(2274709583594881869161734565776828765441, (1,2,4,5,6,8,9,10,12,13,14,16,17,18), (1,2,6,8,9,10,12,13,14,16,18),
       'a92964bf010dcb30b30fe6da77118fee806d8cf83ccdf7f3b72f6a9fb7fa277d'),
    4:(19048100074488788091781513290339911265583125197211000197798842068759199496586580914710266913791094584632851,
       (2,4,6), (2,4,6), '2792d3cae5de41df84eed42d45f8d08b090171c076c636ff3d2c9baf2157be41'),
}
THIRD={
    1:(3083, tuple(range(2,123,2)), tuple(range(2,123,2)),
       '564a9788a01f480c4bc774e1ff2f9cccca795df14e5bb7c9008be070a3f04fb1'),
    2:(44478704592031, tuple(range(2,41,2)), tuple(g for g in range(2,41,2) if g not in (12,16)),
       'fd513ad5a35bfa7d0887c3f340359240829703d46371a51654dd5dafd78c239f'),
}
FOURTH={
    12:(292614709, tuple(k for k in range(1,47) if k%4!=3),
       'e165accc31d572f520262ad05737b557bb750384dc4c43b8a144c6e9b1819f58'),
    16:(17749, tuple(k for k in range(1,81) if k%4!=3),
       '905528da568c51e6689cd9183f3b961d8254c5133a8408c6ad371dd66a285d4a'),
}


def sig(p,e): return (p**(e+1)-1)//(p-1)
def abund(p,e): return Fraction(sig(p,e),p**e)


def val(n,p):
    e=0
    while n%p==0:n//=p;e+=1
    return e


def exact(rows):
    x=prod(p**e for p,e in rows)
    raw=prod(sig(p,e) for p,e in rows)
    o=sum(e%2 for _,e in rows)
    assert o<=1 and (raw & -raw)==2**o
    odd=raw//2**o
    d=odd
    for p,_ in rows:d//=p**val(d,p)
    return x,raw,odd,d


def axis():
    x,_,_,d=exact(ROWS)
    assert val(d,A)==1
    e=1
    live=[]
    while x*(d//A)*A**e<=B:
        if e%2==0 or (A%4==1 and e%4==1):
            rows=[*ROWS,(A,e)]
            v,raw,odd,remainder=exact(rows)
            if v*remainder<=B and raw<=2*v and all(val(odd,p)<=k for p,k in rows):live.append(e)
        e+=1
    assert e==44 and tuple(live)==EXPECTED
    return live,e


def check(e,j,independent,child=None,third=None,fourth=None,fifth=None):
    assert set(j)=={'ec','pock','roots','edges','bad','head'} and not (j['ec'].keys() & j['pock'].keys())
    ec,pk=j['ec'],j['pock']

    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64:return prime64(n)
        if str(n) in ec:return certify_ecpp(n,ec[str(n)])
        factors=pk[str(n)]
        k=1
        seen=set()
        for q,a,w in factors:
            assert 1<q<n and q not in seen and prime(q) and 1<=a<=n.bit_length() and 1<w<n
            assert pow(w,n-1,n)==1 and gcd(pow(w,(n-1)//q,n)-1,n)==1
            k*=q**a
            seen.add(q)
        assert (n-1)%k==0 and k*k>n
        return True

    rows=[*ROWS,(A,e)]
    if child is not None:rows.append(child)
    if third is not None:rows.append(third)
    if fourth is not None:rows.append(fourth)
    if fifth is not None:rows.append(fifth)
    x,raw,odd,d=exact(rows)
    roots,edges,bad,head=(j[k] for k in ('roots','edges','bad','head'))
    exact_bases={p for p,_ in rows}
    vertices=set(roots)|{p for p,_ in edges}
    assert len(set(roots))==len(roots) and len(set(bad))==len(bad)
    assert all(prime(p) and p not in exact_bases|vertices for p in bad)
    assert all(d%p==0 and prime(p) for p in roots)
    assert all(d%p!=0 for p,_ in edges)
    def least(p,h):
        v=h+h%2
        return min(v,h+(1-h)%4) if all(k%2==0 for _,k in rows) and p%4==1 else v
    ab=Fraction(raw,x)*prod(abund(p,least(p,val(d,p))) for p in roots)
    assert ab<=2 and all(ab*abund(p,least(p,1))>2 for p in bad)
    st=C.State(rows,absent=bad)
    assert not st.conflict and (st.X,st.S,st.D)==(x,odd,d) and st.bad==tuple(bad)
    C.validate_forest(st,roots,edges,head,prime)
    # An exact base supplied to its entire valuation cannot receive new inputs.
    saturated=tuple(p for p,k in rows if val(odd,p)==k)
    st.bad=(*st.bad,*saturated)
    one,_=C.Forest(st,roots,edges,head).lower()
    two=independent(st,roots,edges)
    assert one>B and two>B, e
    print(json.dumps(dict(t=18,f=4,receiver=A,exponent=e,status='PROVED',roots=len(roots),
                          edges=len(edges),saturated=saturated,child=child,third=third,fourth=fourth,fifth=fifth,
                          compose_bits=one.bit_length(),independent_gt_B=True)),flush=True)


def check_daughters(e,independent):
    p,found,forest_leaves,digest=DAUGHTERS[e]
    blob=(HERE/f'Daughters{e}.json.gz').read_bytes()
    assert sha256(blob).hexdigest()==digest
    j=json.loads(gzip.decompress(blob))
    assert set(j)=={'ec','exponents'} and tuple(sorted(map(int,j['exponents'])))==forest_leaves
    assert certify_ecpp(p,j['ec'])
    rows=[*ROWS,(A,e)]
    x,_,_,d=exact(rows)
    c=val(d,p)
    assert c==1
    found_again=[]
    f=c
    while x*(d//p**c)*p**f<=B:
        if f%2==0 or (e%2==0 and p%4==1 and f%4==1):
            z=[*rows,(p,f)]
            w,raw,odd,r=exact(z)
            if w*r<=B and raw<=2*w and all(val(odd,q)<=k for q,k in z):found_again.append(f)
        f+=1
    assert tuple(found_again)==found
    for f in forest_leaves:check(e,j['exponents'][str(f)],independent,(p,f))
    arithmetic=[]
    if e==2:
        # The daughter at exponent 17 is Euler; all compelled 3,7,11,13
        # are ordinary. Their squares already overflow abundancy.
        for f in (5,17):
            zs=[*rows,(p,f)]
            w,raw,odd,_=exact(zs)
            extra=(3,7,11,13)
            assert all(prime64(q) and odd%q==0 for q in extra)
            assert Fraction(raw,w)*prod(abund(q,2) for q in extra)>2
            arithmetic.append(f)
    remaining=sorted(set(found)-set(forest_leaves)-set(arithmetic))
    print(json.dumps(dict(t=18,f=4,receiver=A,exponent=e,child_prime=p,child_axis=found,
                          child_forests=forest_leaves,child_arithmetic=arithmetic,child_remaining=remaining,
                          status='OPEN' if remaining else 'PROVED')),flush=True)
    return remaining


def check_third(e,ambient,independent):
    q,expected,forest_leaves,digest=THIRD[e]
    (f,)=ambient
    p=DAUGHTERS[e][0]
    assert prime64(q)
    rows=[*ROWS,(A,e),(p,f)]
    x,_,_,d=exact(rows)
    assert val(d,q)==1 and q%4==3
    g=2
    seen=[]
    while x*(d//q)*q**g<=B:
        more=[*rows,(q,g)]
        w,raw,odd,r=exact(more)
        if w*r<=B and raw<=2*w and all(val(odd,v)<=k for v,k in more):seen.append(g)
        g+=2
    assert tuple(seen)==expected
    blob=(HERE/f'Third{e}.json.gz').read_bytes()
    assert sha256(blob).hexdigest()==digest
    j=json.loads(gzip.decompress(blob))
    assert set(j)=={'ec','pock','leaves'} and tuple(sorted(map(int,j['leaves'])))==forest_leaves
    assert set(forest_leaves)<=set(seen)
    for g in forest_leaves:
        check(e,{**j['leaves'][str(g)],'ec':j['ec'],'pock':j['pock']},independent,(p,f),(q,g))
    remain=sorted(set(seen)-set(forest_leaves))
    print(json.dumps(dict(t=18,f=4,receiver=A,exponent=e,child=[p,f],third_prime=q,
                          third_axis=expected,third_forests=forest_leaves,third_remaining=remain)),flush=True)
    return remain


def check_fourth(g,independent):
    r,expected,digest=FOURTH[g]
    e,f=2,4
    p=DAUGHTERS[e][0]
    q=THIRD[e][0]
    assert prime64(r) and r%4==1
    rows=[*ROWS,(A,e),(p,f),(q,g)]
    x,_,_,d=exact(rows)
    assert val(d,r)==1
    k=1
    live=[]
    while x*(d//r)*r**k<=B:
        if k%4!=3:
            z=[*rows,(r,k)]
            w,raw,odd,rem=exact(z)
            if w*rem<=B and raw<=2*w and all(val(odd,v)<=a for v,a in z):live.append(k)
        k+=1
    assert tuple(live)==expected
    blob=(HERE/f'Fourth{g}.json.gz').read_bytes()
    assert sha256(blob).hexdigest()==digest
    j=json.loads(gzip.decompress(blob))
    assert set(j)=={'ec','pock','leaves','arith'} and not j['leaves'].keys() & j['arith'].keys()
    forests,arith=(sorted(map(int,j[key])) for key in ('leaves','arith'))
    assert set(forests+arith)<=set(live)
    for k in forests:
        check(e,{**j['leaves'][str(k)],'ec':j['ec'],'pock':j['pock']},independent,(p,f),(q,g),(r,k))
    for k in arith:
        rr=[*rows,(r,k)]
        w,raw,odd,_=exact(rr)
        ps=j['arith'][str(k)]
        assert len(ps)==len(set(ps)) and all(prime64(v) and v not in dict(rr) and odd%v==0 for v in ps)
        def least(v):
            a=val(odd,v)
            return min(a+a%2,a+(1-a)%4) if k%2==0 and v%4==1 else a+a%2
        assert Fraction(raw,w)*prod(abund(v,least(v)) for v in ps)>2
    remain=sorted(set(live)-set(forests)-set(arith))
    print(json.dumps(dict(t=18,f=4,receiver=A,exponent=e,child=[p,f],third=[q,g],fourth_prime=r,
                          fourth_axis=expected,fourth_forests=forests,fourth_arithmetic=arith,
                          fourth_remaining=remain)),flush=True)
    return remain


def check_fifth(independent):
    e,f,g,k,r,z=2,4,12,22,292614709,1592440477
    p=DAUGHTERS[e][0]
    q=THIRD[e][0]
    rows=[*ROWS,(A,e),(p,f),(q,g),(r,k)]
    w,_,_,d=exact(rows)
    assert prime64(z) and z%4==1 and val(d,z)==1
    u=1
    live=[]
    while w*(d//z)*z**u<=B:
        if u%4!=3:
            a,raw,odd,rem=exact([*rows,(z,u)])
            if a*rem<=B and raw<=2*a and all(val(odd,v)<=j for v,j in [*rows,(z,u)]):live.append(u)
        u+=1
    assert tuple(live)==tuple(s for s in range(1,23) if s%4!=3)
    blob=(HERE/'Fifth.json.gz').read_bytes()
    assert sha256(blob).hexdigest()=='88bb08eb08a671f09977cd805c4dd4bc190b05b68a2e47c489a41bfd16c5c8f7'
    j=json.loads(gzip.decompress(blob))
    assert set(j)=={'ec','pock','leaves','arith'} and not j['leaves'].keys() & j['arith'].keys()
    forests,arith=(sorted(map(int,j[k])) for k in ('leaves','arith'))
    assert sorted(forests+arith)==live and arith==[5,17]
    for n in arith:
        rr=[*rows,(z,n)]
        a,raw,odd,_=exact(rr)
        ps=j['arith'][str(n)]
        assert len(ps)==len(set(ps)) and all(prime64(v) and v not in dict(rr) and odd%v==0 for v in ps)
        assert Fraction(raw,a)*prod(abund(v,val(odd,v)+val(odd,v)%2) for v in ps)>2
    for n in forests:
        check(e,{**j['leaves'][str(n)],'ec':j['ec'],'pock':j['pock']},independent,(p,f),(q,g),(r,k),(z,n))
    print(json.dumps(dict(t=18,f=4,receiver=A,exponent=e,child=[p,f],third=[q,g],fourth=[r,k],
                          fifth_prime=z,fifth_axis=live,fifth_forests=forests,fifth_arithmetic=arith,
                          fifth_remaining=[],status='PROVED')),flush=True)


def main():
    assert __debug__ and C.B==B and C.ORDER[0]==19
    blob=(HERE/'Forests.json.gz').read_bytes()
    assert sha256(blob).hexdigest()==DIGEST
    packet=json.loads(gzip.decompress(blob))
    assert set(packet)=={'ec','exponents'} and list(sorted(map(int,packet['exponents'])))==list(FORESTS)
    assert Q==sig(19,18) and load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    assert all(prime64(p) for p in (19,S,3,5,11)) and certify_ecpp(A,packet['ec'])
    assert sig(Q,18)%S==0 and sig(S,4)%A==0
    live,tail=axis()
    # e=9 occupies Euler at A. Additional compulsory 3,5,11 are even.
    assert sig(A,9)%(3*5*11)==0 and prod(abund(p,e) for p,e in [*ROWS,(A,9),(3,2),(5,2),(11,2)])>2
    independent=runpy.run_path(str(HERE.parents[2]/'Small/Replay.py'))['independent_forest']
    for e in FORESTS:check(e,packet['exponents'][str(e)],independent)
    residual=set(live)-set(FORESTS)-{9}
    assert residual==set(DAUGHTERS)
    child_remaining={e:check_daughters(e,independent) for e in sorted(residual)}
    remaining=[e for e,fs in child_remaining.items() if fs]
    assert set(remaining)==set(THIRD)
    third_remaining={e:check_third(e,child_remaining[e],independent) for e in remaining}
    assert not third_remaining[1] and set(third_remaining[2])==set(FOURTH)
    fourth_remaining={g:check_fourth(g,independent) for g in sorted(FOURTH)}
    assert fourth_remaining=={12:[22],16:[]}
    check_fifth(independent)
    print(json.dumps(dict(key=[19,18],t=18,f=4,receiver=A,status='PROVED',whole_satellite_fiber=True,
                          raw_tail=tail,live=live,forests=FORESTS,arithmetic=[9],remaining=[])),flush=True)


if __name__=='__main__':main()
