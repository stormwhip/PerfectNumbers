"""Two independent forest prices for exact low t=18 satellite subcells."""
import argparse,gzip,json,runpy,sys
from functools import cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path

H=Path(__file__).resolve().parent
W=H.parents[2]
sys.path[:0]=[str(H),str(H.parent)]
from Replay import B,Q,S,axis,base,sigma
Small=runpy.run_path(str(W/'Small/Replay.py'))
C=Small['Compose']
prime64=Small['prime64']
certify_ecpp=Small['certify_ecpp']
ab=Small['abundancy']
minimum=Small['minexp']


def domain(f,g):
    D=axis(*base())[f][1]
    X=19**18*Q**18*S**f
    raw=prod(sigma(p,e)//(1+e%2) for p,e in ((19,18),(Q,18),(S,f)))
    assert prime64(g) and D%g==0 and g%4==3
    rem=D//g**C.valuation(D,g)
    e=2*max(1,(C.valuation(D,g)+1)//2)
    live=[]
    while X*rem*g**e<=B:
        x=X*g**e
        odd=raw*sigma(g,e)
        if (all(odd%p**(k+1) for p,k in ((19,18),(Q,18),(S,f),(g,e)))
                and (1+f%2)*odd<=2*x and x*(odd//gcd(odd,x))<=B):
            live.append(e)
        e+=2
    return live,e


@cache
def prepared():
    return axis(*base())


def verify(f,g,e,*,sub3=None,high7=False,third=None):
    _,D,_=prepared()[f]
    assert D%g==0 and prime64(g) and g%4==3 and e%2==0
    suffix=f'-v3-{sub3}' if sub3 is not None else ''
    path=f'F{f}-{g}-{e}{suffix}.json.gz' if third is None else f'T2-{e}-{third[1]}.json.gz'
    raw=(H/path).read_bytes()
    o=json.loads(gzip.decompress(raw))
    optional=({'sub3'} if sub3 is not None else set()) | ({'pivot','h'} if third is not None else set())
    assert set(o)=={'f','axis','e','roots','edges','bad','head','ec','pock','saturated'} | optional
    assert (o['f'],o['axis'],o['e'])==(f,g,e)
    if high7:assert f==1 and g==103963 and e>=24
    roots,edges,bad,head,ec,pk=(o[k] for k in ('roots','edges','bad','head','ec','pock'))
    assert not ec.keys()&pk.keys()

    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64:return prime64(n)
        k=str(n)
        if k in ec:return certify_ecpp(n,ec[k])
        seen=set()
        F=1
        for p,j,a in pk[k]:
            assert type(p) is type(j) is type(a) is int and 1<p<n and 1<=j<=n.bit_length() and 1<a<n
            assert p not in seen and prime(p)
            assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
            seen.add(p)
            F*=p**j
        assert (n-1)%F==0 and F*F>n
        return True

    rows=[(19,18),(Q,18),(S,f),(g,e)]
    if third is not None:
        p,h=third
        assert f==2 and (o['pivot'],o['h'])==third and prime(p)
        source=prod(C.sig_odd(z,k) for z,k in rows)
        assert source%p==0 and (h%2==0 or h%4==p%4==1)
        rows.append((p,h))
    low={7:4} if high7 else {}
    if sub3 is not None:
        assert (f,g,e)==(1,103963,2) and o['sub3']==sub3
        assert prime64(3) and sigma(g,e)%3==0 and f==1
        low[7]=4
        if sub3=='ge10':low[3]=10
        else:
            assert sub3 in (2,6)
            rows.append((3,sub3))
    X=prod(p**k for p,k in rows)
    odd=prod(C.sig_odd(p,k) for p,k in rows)
    assert all(odd%p**(k+1) for p,k in rows)
    s=C.State(rows,absent=bad,lo=low)
    assert not s.conflict and s.X==X and s.D==odd//gcd(odd,X)
    assert len(bad)==len(set(bad)) and all(prime(z) and z not in {*s.rows,*roots} for z in bad)
    I=prod(ab(p,k) for p,k in rows)
    I*=prod(ab(p,minimum(p,max(C.valuation(s.D,p),low.get(p,0)),s.fixed_euler)) for p in roots)
    assert set(low)<=set(roots)
    assert all(s.D%p==0 and prime(p) for p in roots)
    assert all(I*ab(p,minimum(p,1,s.fixed_euler))>2 for p in bad)
    C.validate_forest(s,roots,edges,head,prime)
    sat=o['saturated']
    assert len(sat)==len(set(sat)) and all(p in s.rows and C.valuation(odd,p)==s.rows[p] for p in sat)
    s.bad=(*s.bad,*sat)
    a=C.Forest(s,roots,edges,head).lower()[0]
    b=Small['independent_forest'](s,roots,edges)
    assert a>B and b>B
    joined=dict(pivot=third[0],h=third[1]) if third is not None else {}
    print(json.dumps(dict(t=18,f=f,axis=g,e=e,edges=len(edges),bits=a.bit_length(),
                          sha256=sha256(raw).hexdigest(),status='PROVED',whole_fiber=False,
                          **joined)),flush=True)


def main():
    assert __debug__
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('f',type=int,choices=(1,2))
    ap.add_argument('--only',type=int)
    variant=ap.add_mutually_exclusive_group()
    variant.add_argument('--large-root-square',action='store_true')
    variant.add_argument('--large-root-high',action='store_true')
    variant.add_argument('--third-axis',type=int)
    opt=ap.parse_args()
    f=opt.f
    if opt.large_root_square:
        assert f==1 and opt.only is None
        low1_square()
        return
    if opt.third_axis is not None:
        assert f==2
        low2_third(opt.third_axis,opt.only)
        return
    if opt.large_root_high:
        assert f==1
        g=103963
    else:
        g=7 if f==1 else 40214467387
    live,tail=domain(f,g)
    if opt.large_root_high:live=[e for e in live if e>=24]
    files={int(p.name.split('.')[0].split('-')[-1]) for p in H.glob(f'F{f}-{g}-*.json.gz')
           if len(p.name.split('-'))==3}
    assert files<=set(live)
    if opt.only is not None:
        assert opt.only in files
        verify(f,g,opt.only,high7=opt.large_root_high)
        return
    for e in sorted(files):verify(f,g,e,high7=opt.large_root_high)
    remain=sorted(set(live)-files)
    print(json.dumps(dict(t=18,f=f,axis=g,strict_raw_tail=tail,verified_exact_exponents=sorted(files),
                          remaining_exact_exponents=remain,status='OPEN' if remain else 'PROVED',
                          whole_fiber=False)),flush=True)

def low1_square():
    g=103963
    D=axis(*base())[1][1]
    assert D%(7*67*g)==0 and sigma(g,2)%(3*487*7397953)==0
    ps=(19,7,67,g,3,487,7397953,11,13)
    assert len(ps)==len(set(ps)) and all(prime64(p) for p in ps)
    lower=ab(19,18)*ab(Q,18)*ab(S,1)*ab(7,4)*ab(67,2)*ab(g,2)*ab(487,2)*ab(7397953,2)
    assert sigma(3,4)%11==0 and lower*ab(3,4)*ab(11,2)>2
    assert sigma(3,8)%13==0 and lower*ab(3,8)*ab(13,2)>2
    for v in (2,6,'ge10'):verify(1,g,2,sub3=v)
    assert tuple(range(2,10,2))==(2,4,6,8)
    print(json.dumps(dict(t=18,f=1,v7_min=4,v103963=2,status='PROVED',whole_fiber=False,
                          exact_v3_arithmetic=[4,8],forest_v3=[2,6,'ge10'],open_v3=[])),flush=True)


def low2_third(e,only):
    from Third2 import domain as third_domain,U
    p,live,tail=third_domain(e)
    covered=set()
    proofs={int(fn.name.split('-')[-1].split('.')[0]) for fn in H.glob(f'T2-{e}-*.json.gz')
            if len(fn.name.split('-'))==3}
    assert proofs<=set(live)
    if only is None:
        selected=sorted(proofs)
    else:
        assert only in proofs
        selected=[only]
    for h in selected:
        verify(2,U,e,third=(p,h))
        covered.add(h)
    if only is None:
        if e==6:
            assert 4 in live and proofs  # also certifies the large pivot prime
            rows=[(19,18),(Q,18),(S,2),(U,6),(p,4)]
            ps=(3,5,11,61,127,1033,3739)
            assert all(prime64(q) for q in ps) and not set(ps)&set(dict(rows))
            assert prod(sigma(q,k) for q,k in rows)%prod(ps)==0
            assert (prod(ab(q,k) for q,k in rows)
                    *prod(ab(q,1 if q%4==1 else 2) for q in ps))>2
            covered.add(4)
        if e==10:
            assert covered and 5 in live
            rows=[(19,18),(Q,18),(S,2),(U,10),(p,5)]
            assert p%4==1 and all(prime64(q) for q in (3,5,7))
            assert sigma(p,5)%(3*5*7)==0
            assert prod(ab(q,k) for q,k in rows+[(3,2),(5,2),(7,2)])>2
            covered.add(5)
            # Euler p^1 fixes all extra rows to even exponents. A first
            # abundance floor bans five small primes, then their output
            # exclusions raise seven compulsory exponents simultaneously.
            assert 1 in live
            rows=[(19,18),(Q,18),(S,2),(U,10),(p,1)]
            ps={3:4,5:6,23:4,109:6,1033:4,3739:2,11953:6,9349779833045564771:2}
            bans=(7,13,31,71,79)
            assert all(prime64(q) for q in (*ps,*bans)) and not set(ps)&set(bans)
            odd=prod(C.sig_odd(q,k) for q,k in rows)
            assert all(odd%q==0 for q in ps)
            prefix=prod(ab(q,k) for q,k in rows)
            floor=prefix*prod(ab(q,2) for q in ps)
            assert all(floor*ab(q,2)>2 for q in bans)
            assert all(gcd(sigma(q,k),prod(bans))>1 for q,j in ps.items() for k in range(2,j,2))
            assert prefix*prod(ab(q,k) for q,k in ps.items())>2
            covered.add(1)
        residual=sorted(set(live)-covered)
        print(json.dumps(dict(t=18,f=2,U_exponent=e,pivot=p,raw_tail=tail,covered=sorted(covered),
                              remaining=residual,status='PROVED' if not residual else 'OPEN',
                              whole_fiber=False)),flush=True)


if __name__=='__main__':main()
