"""Cold scoped proof at t=18, f=1, v_7>=4 and exact v_103963."""
from functools import cache
from math import gcd,prod
from fractions import Fraction
from pathlib import Path
import argparse,gzip,json,runpy,sys

H=Path(__file__).resolve().parent
W=H.parents[2]
sys.path.insert(0,str(H.parent))
from Replay import B,P,Q,S,base,axis,sigma,prime64,certify_ecpp
Small=runpy.run_path(str(W/'Small/Replay.py'))
C=Small['Compose']
U=103963
Z=3979363572241
PIVOT={4:(Z,60,122),6:(1887831687491,60,122),52:(5707787089,52,106)}
OWNED=(*range(4,24,2),28,30,36,40,42,46,52,58,60)


@cache
def initial():
    return axis(*base())[1]


def domain(e=None):
    """Necessary exact exponent domain before taking any forest exclusions."""
    _,d,_=initial()
    assert prime64(U) and d%U==0
    rows=[(P,18),(Q,18),(S,1)]; p=U
    if e is not None:
        p,_,_=PIVOT[e]
        assert prime64(p)
        rows.append((U,e))
    s=C.State(rows,lo={7:4})
    c=C.valuation(s.D,p)
    assert c>0
    n=c+c%2;live=[]
    while s.base//p**c*p**n<=B:
        a=C.State(rows+[(p,n)],lo={7:4})
        if not a.conflict and a.base<=B and a.S<=a.X:live.append(n)
        n+=2
    maximum,tail=(154,310) if e is None else PIVOT[e][1:]
    expect=(list(range(2,maximum+2,2)),tail)
    assert (live,n)==expect
    return live,n


def verify(raw):
    d=json.loads(gzip.decompress(raw))
    assert set(d)=={'e','zexp','ec','pock','roots','edges','bad','head','saturated'}
    e,j=d['e'],d['zexp']
    assert type(e) is int and e>=4 and e%2==0 and (j is None or e in PIVOT and type(j) is int and j>0 and j%2==0)
    z=PIVOT[e][0] if j is not None else None
    assert not d['ec'].keys() & d['pock'].keys()
    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64:return prime64(n)
        k=str(n)
        if k in d['ec']:return certify_ecpp(n,d['ec'][k])
        F=1;seen=set()
        for q,a,x in d['pock'][k]:
            assert 1<q<n and q not in seen and 1<=a<=n.bit_length() and 1<x<n
            assert prime(q) and pow(x,n-1,n)==1 and gcd(pow(x,(n-1)//q,n)-1,n)==1
            seen.add(q);F*=q**a
        assert (n-1)%F==0 and F*F>n
        return True
    _,D,_=initial()
    assert prime(U) and D%U==0
    rows=[(P,18),(Q,18),(S,1),(U,e)]
    if j is not None:
        assert prime(z) and C.State(rows).D%z==0
        rows.append((z,j))
    x=prod(p**a for p,a in rows);odd=prod(sigma(p,a)//(1+a%2) for p,a in rows)
    assert 2*odd<=2*x
    roots,edges,bad,head,sat=(d[k] for k in ('roots','edges','bad','head','saturated'))
    st=C.State(rows,absent=bad,lo={7:4})
    assert not st.conflict and st.fixed_euler and st.X==x and st.D==odd//gcd(x,odd)
    assert len(roots)==len(set(roots)) and all(prime(p) and st.D%p==0 for p in roots) and 7 in roots
    assert len(bad)==len(set(bad)) and all(p not in set(roots)|st.rows.keys() and prime(p) for p in bad)
    I=Fraction(2*odd,x)*prod(Fraction(sigma(p,a),p**a) for p in roots
           if (a:=Small['minexp'](p,max(C.valuation(st.D,p),st.lo.get(p,0)),True)))
    assert all(I*Fraction(sigma(p,2),p**2)>2 for p in bad)
    C.validate_forest(st,roots,edges,head,prime)
    assert len(sat)==len(set(sat)) and all(p in st.rows and C.valuation(odd,p)==st.rows[p] for p in sat)
    st.bad=(*st.bad,*sat)
    a=C.Forest(st,roots,edges,head).lower()[0]
    b=Small['independent_forest'](st,roots,edges)
    assert a>B and b>B
    return {'f':1,'v7_min':4,'v103963':e,'nested_prime':z,'nested_exponent':j,
            'floor_log10':len(str(a))-1,'status':'PROVED','whole_fiber':False}


def replay(requested=()):
    assert __debug__
    whole=set();nested={e:set() for e in PIVOT}
    for p in sorted(H.glob('F1-*.json.gz')):
        parts=p.name.removesuffix('.json.gz').split('-')
        assert len(parts) in (2,3)
        e=int(parts[1]);j=int(parts[2]) if len(parts)==3 else None
        if not requested or e in requested:
            result=verify(p.read_bytes())
            assert (e,j)==(result['v103963'],result['nested_exponent'])
            print(json.dumps(result),flush=True)
            if j is None:whole.add(e)
            else:nested[e].add(j)
    for e in PIVOT:
        if requested and e not in requested:continue
        live,tail=domain(e);covered=nested[e]
        assert covered<=set(live)
        if covered==set(live):whole.add(e)
        print(json.dumps({'f':1,'v7_min':4,'v103963':e,'nested_prime':PIVOT[e][0],
                          'strict_raw_tail':tail,'closed_nested_exponents':sorted(covered),
                          'remaining_nested_exponents':sorted(set(live)-covered),
                          'whole_v103963_cell_closed':e in whole}),flush=True)
    if requested:
        assert set(requested)<=whole|set(PIVOT)
    live,tail=domain()
    assert whole<=set(live) and 2 not in whole
    return {'f':1,'v7_min':4,'strict_raw_tail':tail,
            'whole_exact_v103963_cells_closed':sorted(whole),
            'remaining_owned_v103963':sorted(set(OWNED)-whole),
            'remaining_v103963':sorted(set(live)-whole),'whole_fiber':False}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('e',type=int,nargs='*')
    print(json.dumps(replay(ap.parse_args().e)),flush=True)


if __name__=='__main__':
    main()
