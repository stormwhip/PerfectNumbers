"""Offline f18/h2 exact complement binding and local forest verification."""
import argparse,json,subprocess,sys
from pathlib import Path
from functools import cache
HERE=Path(__file__).resolve().parent; P=HERE.parents[1];R=P.parent
sys.path[:0]=[str(P/'Continuation'),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from RemainingObligations import paths,T,S
from Recheck import C,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry
FLAGS=['-I','-S','-B','-X','int_max_str_digits=0'];B=10**2400

def read(p):return json.loads(p.read_bytes())

def verify(packet,historical):
    assert __debug__
    baseline=[s for s in paths(read(P/'LocalFrontier.json')) if s[:2]==[18,2]]
    source={tuple(s):[s] for s in baseline}
    for z in historical:
        s=tuple(z['scope']);assert s in source and source[s]==[list(s)]
        rs=[] if z['closed'] else z['remaining']
        assert all(tuple(v[:len(s)])==s and len(v)>len(s) for v in rs)
        source[s]=rs
    remaining={tuple(v) for vv in source.values() for v in vv};assert len(baseline)==21 and len(historical)==17 and len(remaining)==78
    initial=sorted(remaining)
    known=read(HERE.parent/'F18Forest.json')['ecpp']; bank=known|packet['ecpp'];small=PrimeRegistry({})
    @cache
    def ck(q):return PrimeRegistry({str(q):bank[str(q)]})(q) if str(q) in bank else small(q)
    assert ck(T) and ck(S[18]) and C.sigma(19,30)==T and C.sigma(T,18)%S[18]==0
    closed=[];splits=[];used=set()
    def record(q):
        if str(q) in packet['ecpp']:used.add(str(q))
    def check(s,node,rows):
        st=C.State(rows,absent=());assert node['scope']==list(s) and not st.bad
        if 'pivot' in node:
            p=node['pivot'];record(p);assert ck(p) and p not in st.rows and st.D%p==0 and not st.conflict
            d,tail=child_domain(rows,(),p);assert list(map(int,d))==node['spectrum'] and tail==node['tail']
            kids={tuple(k['scope']):k for k in node['children']};assert len(kids)==len(node['children'])
            rem=[];h_closed=[]
            for e,r in d.items():
                ss=(*s,p,int(e)); k=kids.pop(ss,None)
                g=check(ss,k,r) if k else [ss];rem+=g
                if not g:h_closed.append(int(e))
            assert not kids
            splits.append(dict(scope=list(s),owner=p,spectrum=list(map(int,d)),first_unaffordable=tail,closed=h_closed,remaining=[i for i in map(int,d) if i not in h_closed]))
            return rem
        f=node['forest']
        if f is None:assert st.conflict
        else:
            assert not st.conflict
            rs,os,hd=(f[k] for k in ('roots','owners','head')); assert 1<=hd<=1024
            for q in rs+[p for p,_ in os]:record(q)
            C.validate_forest(st,rs,os,hd,ck)
            a=C.Forest(st,rs,os,hd).lower()[0];b=exact_absence_bound(rows,rs,os,hd,(),B)
            assert a==b and a>B and len(str(a))-1==node['floor']
        closed.append(s);return []
    for n in packet['proofs']:
        s=tuple(n['scope']);assert s in remaining; remaining.remove(s)
        rows=[(19,30),(T,18),(S[18],2)]
        for q,e in zip(s[2::2],s[3::2]):
            record(q);assert ck(q) and q not in dict(rows) and e>0
            rows.append((q,e))
        remaining.update(check(s,n,rows))
    assert used==set(packet['ecpp']) and len(set(closed))==len(closed)
    assert not any(s==t[:len(s)] for s in closed for t in remaining)
    return dict(scope=[18,2],closed=not remaining,initial_scopes=initial,closed_exact_scopes=sorted(closed),splits=splits,remaining_scopes=sorted(remaining))

def main():
    p=argparse.ArgumentParser();p.add_argument('--full-predecessor',action='store_true');p.add_argument('--predecessor',type=Path);a=p.parse_args()
    expected=read(HERE/'ExistingCold.json'); h=[z for z in expected if z['scope'][:2]==[18,2]]
    if a.full_predecessor:
        z=json.loads(subprocess.check_output([sys.executable,*FLAGS,str(HERE.parent/'F18Forest.py')]));assert h==[r for r in z if r['scope'][:2]==[18,2]]
    if a.predecessor:
        z=read(a.predecessor);assert {tuple(r['scope']):r for r in h}=={tuple(r['scope']):r for r in z if r['scope'][:2]==[18,2]}
    print(json.dumps(verify(read(HERE/'Packet.json'),h),sort_keys=True))

if __name__=='__main__':main()
