"""Verify only the fixed v3=16 / v5=10 low terminal complement."""
import argparse,json,sys
from functools import cache
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parents[1]; R=P.parent
sys.path[:0]=[str(P/'Continuation'),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from RemainingObligations import T,S,paths
from Recheck import C,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry
ROOT=[18,1,3,16,5,10]; B=10**2400

def read(p):return json.loads(Path(p).read_bytes())
def selected(s):return s[:7]==ROOT+[12207031] and len(s)>=8 and s[7] in (4,12)
def projection(z):
    row,=[v for v in z if v['scope']==ROOT]
    return sorted(s for s in row['remaining'] if selected(s))

def verify(packet,initial,bank):
    assert __debug__ and initial==read(HERE/'Scopes.json') and ROOT in paths(read(P/'LocalFrontier.json'))
    par=read(P/'H1F18Receipt.json'); assert par['scope']==[18,1] and 16 in par['v3_open']
    ban=tuple(par['conditional_bans']);assert ban==(7,11,13,31,43)
    book=packet['ecpp']; assert all(bank[k]==book[k] for k in bank.keys() & book.keys())
    merged=bank|book; small=PrimeRegistry({}); used=set()
    @cache
    def prime(q):
        if str(q) in book:used.add(str(q))
        return PrimeRegistry({str(q):merged[str(q)]})(q) if str(q) in merged else small(q)
    assert all(prime(q) for q in (19,T,S[18],3,5,12207031,33899939683211028917156831,105007244872456434743))
    assert C.sigma(19,30)==T and C.sigma(T,18)%S[18]==0 and C.sigma(S[18],1)==2*5*4241
    assert C.sigma(5,10)%12207031==0
    base=[(19,30),(T,18),(S[18],1),(3,16),(5,10)]
    floors=[]; remaining=[]; leaves={tuple(n['scope']):n for n in packet['proofs']};assert len(leaves)==len(packet['proofs'])
    for s in initial:
        assert selected(s) and len(s)==10
        d,_=child_domain(base,ban,s[6]); r=d[str(s[7])];st=C.State(r,absent=ban);assert st.D%s[8]==0
        children,_=child_domain(r,ban,s[8]); rows=children[str(s[9])];st=C.State(rows,absent=ban)
        n=leaves.pop(tuple(s),None)
        if not n:remaining.append(s);continue
        assert not st.conflict and tuple(st.bad)==ban
        rs,os,hd=(n['forest'][k] for k in ('roots','owners','head'));assert 1<=hd<=1024
        C.validate_forest(st,rs,os,hd,prime)
        a=C.Forest(st,rs,os,hd).lower()[0];b=exact_absence_bound(rows,rs,os,hd,ban,B)
        assert a==b and a>B and len(str(a))-1==n['floor'];floors.append([s,n['floor']])
    assert not leaves and used==set(book)
    return dict(scope=ROOT,target_heights=[4,12],closed=not remaining,initial_scopes=initial,closed_exact_scopes=[s for s,f in floors],remaining_scopes=remaining,floors=floors)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--predecessor',type=Path);a=p.parse_args()
    initial=projection(read(a.predecessor)) if a.predecessor else read(HERE/'Scopes.json')
    print(json.dumps(verify(read(HERE/'Packet.json'),initial,read(HERE.parent/'F18Forest.json')['ecpp']),sort_keys=True))
