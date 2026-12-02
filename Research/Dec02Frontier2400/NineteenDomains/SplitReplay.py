"""Exact forced-pivot recursive replay; caller supplies an independent forest checker."""
from FrozenCore import *
from CubeStrength import strengthened


def prf(book,bp):
    @cache
    def ck(n):
        assert type(n)==int and n>2
        if n<2**64:return pc.prime64(n)
        if str(n) in book:return ecpp(n,book[str(n)])
        return bp(n)
    return ck


def verify_split(rows,ps,mask,r,bp,independent,depth=0):
    assert 0<=depth<8
    prs=[z for i,z in enumerate(ps) if mask>>i&1];bad=[z for z in ps if z not in prs]
    s=C.State(rows,present=prs,absent=bad)
    p=r['pivot'];k=r['aux'];rr=k['roots'];ed=k['owners'];head=k['head']
    ck=prf(k['ecpp']|({str(p):r['pivot_ecpp']} if r['pivot_ecpp'] else {}),bp)
    assert not s.conflict and ck(p) and p not in s.rows and s.D%p==0 and p not in prs
    assert p not in rr and all(z!=p and y!=p for z,y in ed)
    C.validate_forest(s,rr,ed,head,ck)
    v=C.valuation(s.D,p)
    N=C.Forest(s,rr,ed,head).lower()[0]
    assert N==independent(s,rr,ed,head)==int(k['lower']) and N%p**v==0
    M=N//p**v;t=r['tail'];assert t>=v and M*p**t>B and (t==v or M*p**(t-1)<=B)
    opts=[i for i in range(v,t) if s.possible(p,i,v)]
    pieces=r['children'];assert set(pieces)=={str(i) for i in opts}
    closed=[];opened=[]
    for e in opts:
        st=C.State(rows+[(p,e)],present=prs,absent=bad)
        b=pieces[str(e)];kind=b['method'];St=st.S*(2 if st.fixed_euler else 1)
        if kind=='direct':assert st.conflict or st.base>B or St>2*st.X;closed.append(e);continue
        assert not st.conflict and st.base<=B and St<=2*st.X
        if kind=='split':
            x,y=verify_split(rows+[(p,e)],ps,mask,b['record'],bp,independent,depth+1)
            assert not y and x
            closed.append(e);continue
        assert kind in ('strong','open')
        ck=prf(b['ecpp'],bp);C.validate_forest(st,b['roots'],b['owners'],b['head'],ck)
        n,a,c=strengthened(st,b['roots'],b['owners'],b['head'],b['trial'])
        assert n==int(b['lower']) and (n>B)==(kind=='strong')
        (closed if n>B else opened).append(e)
    assert set(closed)|set(opened)==set(opts) and not set(closed)&set(opened)
    return closed,opened
