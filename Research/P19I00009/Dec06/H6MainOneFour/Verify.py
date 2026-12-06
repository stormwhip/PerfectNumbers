"""Check exact independent forest refinements on f12/h6 primary-one, secondary-four."""
import argparse,json,sys
from functools import cache
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=HERE.parents[1]; R=P.parent
sys.path[:0]=[str(P/'Continuation/F'),str(P/'Continuation'),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from Recheck import C,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry
from RemainingObligations import paths
from H42DoubleTails import K
ROOT=[12,6,854308671269,1,28476955709,4]; B=10**2400

def read(p):return json.loads(Path(p).read_bytes())

def verify(packet,receipt):
    assert __debug__ and receipt['key']==[19,30]
    initial=sorted(s['scope'] for s in receipt['rows'] if s['scope'][:6]==ROOT)
    assert len(initial)==27 and initial==packet['initial']==read(HERE/'Initial.json')
    K.H.setup(); stock=K.H.O.owner_registry(); book=packet['ecpp']; used=set()
    previous=read(HERE.parent/'F12/PlaneForest.json')['ecpp']
    assert all(book[k]==previous[k] for k in book.keys()&previous.keys())
    @cache
    def auth(q):
        k=str(q)
        if k in book:
            used.add(k);return PrimeRegistry({k:book[k]})(q)
        if k in previous:return PrimeRegistry({k:previous[k]})(q)
        return stock(q)
    seed=K.seed(6)
    T=(19**31-1)//18
    assert seed=={19:30,T:12,130027:6} and all(auth(q) for q in seed)
    def rows(s):
        r=list(seed.items())
        for q,e in zip(s[2::2],s[3::2]):
            st=C.State(r)
            assert q not in st.rows and st.D%q==0 and auth(q)
            d,_=child_domain(r,(),q); assert str(e) in d
            r=d[str(e)]
        return r
    closes=[];splits=[];typed=[]
    def walk(s,r,n):
        assert s==n['scope'];st=C.State(r)
        if 'hints' in n:
            rr=dict(r); h=n['hints']
            K.H.O.owner_registry=lambda:auth
            try:
                x=K.H.F.E.state(rr)
                assert x is not None and h==sorted(set(h)) and all(x[2]%q==0 and auth(q) for q in h)
                z=K.Z.close_leaf(rr,s,h)
                assert z['scope']==s and z['closed'] and z['why']==n['why']
            finally:
                K.H.O.owner_registry=lambda:stock
            typed.append(s);closes.append(s);return []
        if 'pivot' in n:
            q=n['pivot']; assert auth(q) and not st.conflict and q not in st.rows and st.D%q==0 and C.valuation(st.D,q)==1
            d,tail=child_domain(r,(),q); assert list(map(int,d))==n['spectrum'] and tail==n['tail']
            entries={tuple(c['scope']):c for c in n['children']};assert len(entries)==len(n['children'])
            rem=[];closed=[]
            for e,rr in d.items():
                t=s+[q,int(e)]; item=entries.pop(tuple(t),None); left=walk(t,rr,item) if item else [t];rem+=left
                if not left:closed.append(int(e))
            assert not entries
            if not d:closes.append(s)
            splits.append(dict(scope=s,owner=q,spectrum=list(map(int,d)),first_unaffordable=tail,closed=closed,remaining=[int(e) for e in d if int(e) not in closed]));return rem
        f=n['forest']
        if f is None:assert st.conflict
        else:
            assert not st.conflict
            rs,os,hd=(f[k] for k in ('roots','owners','head')); assert 1<=hd<=1024
            C.validate_forest(st,rs,os,hd,auth)
            a=C.Forest(st,rs,os,hd).lower()[0]
            assert a>B and a==exact_absence_bound(r,rs,os,hd,st.bad,B) and len(str(a))-1==n['floor']
        closes.append(s);return []
    entries={tuple(x['scope']):x for x in packet['proofs']}; assert len(entries)==len(packet['proofs'])
    rem=[]
    for s in initial:
        root=entries.pop(tuple(s),None);r=rows(s);rem+=walk(s,r,root) if root else [s]
    assert not entries and set(book)==used
    final=sorted(closes+rem);assert all(a!=b[:len(a)] for a,b in zip(final,final[1:]))
    return dict(scope=ROOT,closed=not rem,initial_scopes=initial,closed_exact_scopes=sorted(closes),remaining_scopes=sorted(rem),splits=splits,arithmetic_cuts=sorted(typed))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--predecessor',required=True,type=Path);a=p.parse_args()
    print(json.dumps(verify(read(HERE/'Packet.json'),read(a.predecessor)),sort_keys=True))
