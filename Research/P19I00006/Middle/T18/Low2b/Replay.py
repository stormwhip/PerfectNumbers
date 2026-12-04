"""Cold replay for exact t=18, v_S=2, v_40214467387=16."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from math import gcd,prod
import gzip,json,runpy
from functools import cache

H=Path(__file__).resolve().parent
X=runpy.run_path(str(H.parent/'Low4/Replay.py'))
Q,S,B=X['Q'],X['S'],X['B']
sig,exact,val,abund=X['sig'],X['exact'],X['val'],X['abund']
C,prime64,certify_ecpp=X['C'],X['prime64'],X['certify_ecpp']
U,P=40214467387,18757699
ROWS=[(19,18),(Q,18),(S,2),(U,16)]
EXPECTED=tuple(range(2,83,2))
DIGEST='911487addb556901ec4332ec71eeff057fa1aebc4d0f187135bb17b827809aa0'
CHILD={
    18:(1315074464435700951907,22,'a266d787a1d1e30f73e950969f4d865bbe4c581825497688cc64e1e7ca9bf24a'),
    22:(1177885063,48,'0540db991b72281092131079c8e0fdbbd2f7ddb33079bd319dce6a1088894ac2'),
    30:(3739,106,'190862114000d11fc8e9db250d67ce9e6683c21d35a4d6923e70030b3c2ff685'),
    36:(3739,94,'4214889f85368c2f9881ef5852fd7f80fc141bab2028eb8ad18eec64c58e3572'),
}


def axis():
    assert all(prime64(p) for p in (19,S,U,P)) and U%4==P%4==3
    assert sig(19,18)==Q and X['load_registry'](X['R']/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    assert sig(Q,18)%S==0 and sig(S,2)%U==0
    x,_,_,d=exact(ROWS)
    assert val(d,P)==1
    g=2
    seen=[]
    while x*(d//P)*P**g<=B:
        rows=[*ROWS,(P,g)]
        w,raw,odd,r=exact(rows)
        if w*r<=B and raw<=2*w and all(val(odd,p)<=k for p,k in rows):seen.append(g)
        g+=2
    assert g==166 and tuple(seen)==EXPECTED
    return seen


def verify(rows,book,ec,pk,independent):
    roots,edges,bad,head=(book[k] for k in ('roots','edges','bad','head'))
    assert set(book)=={'roots','edges','bad','head'} and not ec.keys()&pk.keys()
    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64:return prime64(n)
        k=str(n)
        if k in ec:return certify_ecpp(n,ec[k])
        F=1;seen=set()
        for q,e,a in pk[k]:
            assert 1<q<n and q not in seen and prime(q) and 1<=e<=n.bit_length() and 1<a<n
            assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
            F*=q**e;seen.add(q)
        assert (n-1)%F==0 and F*F>n
        return True
    x,raw,odd,d=exact(rows)
    z=C.State(rows,absent=bad)
    assert not z.conflict and (z.X,z.S,z.D)==(x,odd,d) and tuple(bad)==z.bad
    assert C.ORDER[0]==19 and C.B==B
    assert len(set(bad))==len(bad) and all(prime(p) and p not in {*z.rows,*roots} for p in bad)
    assert all(d%p==0 and prime(p) for p in roots)
    def least(p,e):
        even=e+e%2
        return min(even,e+(1-e)%4) if not z.fixed_euler and p%4==1 else even
    a=Fraction(raw,x)*prod(abund(p,least(p,val(d,p))) for p in roots)
    assert all(a*abund(p,least(p,1))>2 for p in bad)
    C.validate_forest(z,roots,edges,head,prime)
    sat=tuple(p for p,e in rows if val(odd,p)==e)
    z.bad=(*z.bad,*sat)
    v,_=C.Forest(z,roots,edges,head).lower()
    assert v>B and independent(z,roots,edges)>B
    return len(roots),len(edges),v.bit_length()


def check_packet(j,rows,pivot,expected,independent,ancestor=None):
    assert set(j)=={'ec','pock','leaves','arith'} and not j['leaves'].keys() & j['arith'].keys()
    ks,ak=(sorted(map(int,j[key])) for key in ('leaves','arith'))
    assert set(ks+ak)<=set(expected)
    for h in ak:
        rr=[*rows,(pivot,h)]
        x,raw,odd,_=exact(rr)
        ps=j['arith'][str(h)]
        assert len(set(ps))==len(ps) and all(p not in dict(rr) and odd%p==0 and prime64(p) for p in ps)
        def least(p):
            e=val(odd,p)
            return min(e+e%2,e+(1-e)%4) if p%4==1 else e+e%2
        assert Fraction(raw,x)*prod(abund(p,least(p)) for p in ps)>2
    for h in ks:
        r,n,b=verify([*rows,(pivot,h)],j['leaves'][str(h)],j['ec'],j['pock'],independent)
        print(json.dumps(dict(t=18,f=2,receiver=U,e=16,pivot=pivot,h=h,parent=ancestor,
                              status='PROVED',roots=r,edges=n,bits=b)),flush=True)
    return ks,ak,sorted(set(expected)-set(ks)-set(ak))


def child_axis(h,independent):
    q,top,digest=CHILD[h]
    raw=(H/f'Child{h}.json.gz').read_bytes()
    assert sha256(raw).hexdigest()==digest
    j=json.loads(gzip.decompress(raw))
    ec,pk=j.pop('pivot_ec'),j.pop('pivot_pock')
    if q<2**64:
        assert prime64(q)
    elif ec is not None:
        assert pk is None and certify_ecpp(q,ec)
    else:
        # This pivot's Pocklington factors are all in the MR64 range.
        F=1; seen=set()
        for p,k,a in pk:
            assert 1<p<2**64 and p not in seen and prime64(p) and 1<=k<=q.bit_length() and 1<a<q
            assert pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1
            F*=p**k;seen.add(p)
        assert (q-1)%F==0 and F*F>q
    assert q%4==3
    rows=[*ROWS,(P,h)]
    x,_,_,d=exact(rows)
    assert val(d,q)==1
    f=2;found=[]
    while x*(d//q)*q**f<=B:
        rr=[*rows,(q,f)]
        w,raw,odd,r=exact(rr)
        if w*r<=B and raw<=2*w and all(val(odd,v)<=k for v,k in rr):found.append(f)
        f+=2
    assert found==list(range(2,top+1,2))
    ks,ak,remaining=check_packet(j,rows,q,found,independent,ancestor=h)
    print(json.dumps(dict(t=18,f=2,receiver=U,e=16,pivot=P,h=h,child=q,child_axis=found,
                          child_forests=ks,child_arithmetic=ak,child_remaining=remaining)),flush=True)
    return remaining


def main():
    assert __debug__
    expected=axis()
    blob=(H/'Forests.json.gz').read_bytes()
    assert sha256(blob).hexdigest()==DIGEST
    independent=runpy.run_path(str(H.parents[2]/'Small/Replay.py'))['independent_forest']
    ks,ak,remain=check_packet(json.loads(gzip.decompress(blob)),ROWS,P,expected,independent)
    assert set(CHILD)<=set(remain)
    sub={h:child_axis(h,independent) for h in CHILD}
    remain=[h for h in remain if h not in sub or sub[h]]
    print(json.dumps(dict(key=[19,18],t=18,f=2,receiver=U,e=16,pivot=P,exact=expected,closed=ks,arithmetic=ak,remaining=remain,
                          child_remaining={h:s for h,s in sub.items() if s},status='OPEN' if remain else 'PROVED',
                          whole_receiver_exponent=not remain)),flush=True)

if __name__=='__main__':main()
