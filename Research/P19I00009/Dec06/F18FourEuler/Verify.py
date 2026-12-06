"""Cold verifier for the six exact 13299301-Euler leaves only."""
import argparse,json,sys
from functools import cache
from pathlib import Path
HERE=Path(__file__).resolve().parent; P=HERE.parents[1];R=P.parent
sys.path[:0]=[str(P/'Continuation'),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from RemainingObligations import T,S,paths
from Recheck import C,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry
ROOT=[18,4,13299301,1]; START=[ROOT+[23497,e] for e in (2,4,6,10,18,22)]; B=10**2400

def read(p):return json.loads(Path(p).read_bytes())
def projection(forest,role):
    assert role['scope']==[18,4]
    return dict(forest=[x for x in forest if x['scope']==ROOT],role=sorted([x for x in role['proofs'] if x['scope'][:4]==ROOT],key=lambda x:x['scope']))

def verify(packet,pre):
    assert __debug__ and ROOT in paths(read(P/'LocalFrontier.json'))
    base=[(19,30),(T,18),(S[18],4),(13299301,1)]
    hist,=pre['forest']; assert hist['scope']==ROOT and hist['pivot']==23497 and not hist['closed']
    d,tail=child_domain(base,(),23497)
    assert list(map(int,d))==hist['spectrum'] and tail==hist['tail']
    assert hist['remaining']==[ROOT+[23497,e] for e in (2,4,6,10,18,22,28,30,40,60)]
    cuts=[x['scope'] for x in pre['role'] if x['closed'] and x['why']=='fixed_euler'];assert cuts==[ROOT+[23497,e] for e in (28,30,40,60)]
    initial=sorted(s for s in hist['remaining'] if s not in cuts);assert initial==START
    stock=read(HERE.parent/'F18Forest.json')['ecpp']; book=packet['ecpp']; assert all(stock[k]==book[k] for k in stock.keys() & book.keys())
    bank=stock|book; small=PrimeRegistry({});used=set()
    @cache
    def prime(q):
        k=str(q)
        if k in book: used.add(k)
        return PrimeRegistry({k:bank[k]})(q) if k in bank else small(q)
    assert all(prime(q) for q,e in base) and prime(23497)
    assert C.sigma(19,30)==T and C.sigma(T,18)%S[18]==0
    assert C.State(base,absent=()).D%23497==0
    leaves=[];splits=[]
    def walk(s,rows,node):
        assert node['scope']==s and [q for q,e in rows if e%2]==[13299301]
        st=C.State(rows,absent=());assert not st.bad
        if 'pivot' not in node:
            if (f:=node['forest']) is None:assert st.conflict
            else:
                rs,os,hd=(f[k] for k in ('roots','owners','head'));assert not st.conflict and 1<=hd<=1024
                C.validate_forest(st,rs,os,hd,prime)
                a=C.Forest(st,rs,os,hd).lower()[0];assert a>B and a==exact_absence_bound(rows,rs,os,hd,(),B)
                assert len(str(a))-1==node['floor']
            leaves.append(s);return []
        p=node['pivot'];assert prime(p) and not st.conflict and p not in st.rows and st.D%p==0
        d,t=child_domain(rows,(),p); live=list(map(int,d)); assert live==node['spectrum'] and t==node['tail']
        kids={tuple(k['scope']):k for k in node['children']}; assert len(kids)==len(node['children'])
        rem=[]; closed=[]
        for e,rr in d.items():
            ss=s+[p,int(e)]; k=kids.pop(tuple(ss),None)
            zz=walk(ss,rr,k) if k is not None else [ss];rem+=zz
            if not zz:closed.append(int(e))
        assert not kids
        splits.append(dict(scope=s,owner=p,spectrum=live,first_unaffordable=t,closed=closed,remaining=[e for e in live if e not in closed]))
        return rem
    nodes={tuple(n['scope']):n for n in packet['proofs']}; assert len(nodes)==len(packet['proofs'])
    remaining=[]
    for s in initial:
        n=nodes.pop(tuple(s),None); remaining.extend(walk(s,d[str(s[-1])],n) if n else [s])
    assert not nodes and used==set(book)
    all_scopes=sorted(leaves+remaining);assert all(a!=b[:len(a)] for a,b in zip(all_scopes,all_scopes[1:]))
    return dict(scope=ROOT,closed=not remaining,initial_scopes=initial,closed_exact_scopes=sorted(leaves),remaining_scopes=sorted(remaining),splits=splits)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--predecessor',nargs=2,metavar=('FOREST','ROLE'));a=p.parse_args()
    expected=read(HERE/'Predecessor.json')
    if a.predecessor:assert projection(*map(read,a.predecessor))==expected
    print(json.dumps(verify(read(HERE/'Packet.json'),expected),sort_keys=True))

if __name__=='__main__':main()
