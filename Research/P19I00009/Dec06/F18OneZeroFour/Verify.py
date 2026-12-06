"""Cold strict forest and compulsory partitions for only v5=4, v71=2 or 4."""
import argparse,json,sys
from functools import cache
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parents[1];R=P.parent
sys.path[:0]=[str(P/'Continuation'),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from RemainingObligations import T,S,paths
from Recheck import C,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry
ROOT=[18,1,3,0,5,4];ROOTS=[ROOT+[71,e] for e in (2,4)]; B=10**2400

def read(p):return json.loads(Path(p).read_bytes())
def project(z):
    matches=[v for v in z if v['scope']==ROOT];assert len(matches)<=1
    assert matches; return sorted(s for s in matches[0]['remaining'] if any(s[:len(r)]==r for r in ROOTS))

def verify(packet,initial,bank):
    assert __debug__ and initial==ROOTS and ROOT in paths(read(P/'LocalFrontier.json'))
    h=read(P/'H1F18Receipt.json'); bans=(3,);assert 0 in h['v3_open']
    book=packet['ecpp'];assert all(bank[k]==book[k] for k in bank.keys()&book.keys());registry=bank|book;used=set();small=PrimeRegistry({})
    @cache
    def auth(p):
        k=str(p)
        if k in book:used.add(k)
        return PrimeRegistry({k:registry[k]})(p) if k in registry else small(p)
    assert all(auth(p) for p in (19,T,S[18],3,5)) and C.sigma(19,30)==T and C.sigma(T,18)%S[18]==0 and C.sigma(S[18],1)==2*5*4241
    base=[(19,30),(T,18),(S[18],1),(5,4)]; assert auth(71) and C.sigma(5,4)==11*71; d,_=child_domain(base,bans,71); assert all(str(s[-1]) in d for s in ROOTS); done=[];splits=[]
    def visit(s,rr,n):
        assert n['scope']==s; st=C.State(rr,absent=bans);assert tuple(st.bad)==bans
        if 'pivot' in n:
            q=n['pivot'];assert auth(q) and not st.conflict and q not in st.rows and st.D%q==0
            d,t=child_domain(rr,bans,q);assert list(map(int,d))==n['spectrum'] and t==n['tail']
            kids={tuple(c['scope']):c for c in n['children']};assert len(kids)==len(n['children'])
            closed=[];rem=[]
            for e,r in d.items():
                x=s+[q,int(e)];c=kids.pop(tuple(x),None);left=visit(x,r,c) if c else [x];rem+=left
                if not left:closed.append(int(e))
            assert not kids
            if not d:done.append(s)
            splits.append(dict(scope=s,owner=q,spectrum=list(map(int,d)),first_unaffordable=t,closed=closed,remaining=[j for j in map(int,d) if j not in closed]))
            return rem
        f=n['forest']
        if f is None:assert st.conflict
        else:
            assert not st.conflict
            rs,os,hd=(f[k] for k in ('roots','owners','head'));assert 1<=hd<=1024
            C.validate_forest(st,rs,os,hd,auth)
            a=C.Forest(st,rs,os,hd).lower()[0];assert a>B and a==exact_absence_bound(rr,rs,os,hd,bans,B) and len(str(a))-1==n['floor']
        done.append(s);return []
    entries={tuple(n['scope']):n for n in packet['proofs']}; assert len(entries)==len(packet['proofs'])
    remaining=[]
    for r in ROOTS:
        n=entries.pop(tuple(r),None); remaining+=visit(r,d[str(r[-1])],n) if n else [r]
    assert not entries
    assert used==set(book)
    final=sorted(done+remaining);assert all(a!=b[:len(a)] for a,b in zip(final,final[1:]))
    return dict(scope=ROOT,closed=not remaining,initial_scopes=initial,closed_exact_scopes=sorted(done),remaining_scopes=sorted(remaining),splits=splits)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--predecessor',type=Path);a=p.parse_args()
    ini=project(read(a.predecessor)) if a.predecessor else ROOTS
    print(json.dumps(verify(read(HERE/'Packet.json'),ini,read(HERE.parent/'F18Forest.json')['ecpp']),sort_keys=True))
