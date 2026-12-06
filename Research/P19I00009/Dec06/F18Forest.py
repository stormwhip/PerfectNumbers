"""Authenticate exact f18 forest cuts under the canonical residual cells."""
import argparse
from functools import cache
import json
from pathlib import Path
import sys
from subprocess import check_output

HERE=Path(__file__).resolve().parent
H=HERE.parent
C0=H/'Continuation'
R=H.parent
sys.path[:0]=[str(C0),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from Recheck import C, exact_absence_bound, child_domain
from BigPrime import PrimeRegistry
from RemainingObligations import paths,T,S

B=10**2400
FLAGS=['-I','-S','-B','-X','int_max_str_digits=0']


def verify(packet):
    assert __debug__ and packet['key']==[19,30]
    f=json.loads((H/'LocalFrontier.json').read_bytes())
    source={tuple(s) for s in paths(f) if s[0]==18}
    par=json.loads(check_output([sys.executable,*FLAGS,str(H/'H1F18.py'),'--check']))
    assert par['scope']==[18,1]
    book=packet['ecpp']
    regs={p:PrimeRegistry({p:c}) for p,c in book.items()}
    small=PrimeRegistry({})

    @cache
    def auth(q):
        p=str(q)
        return regs[p](q) if p in regs else small(q)
    assert all(auth(p) for p in (19,T,S[18])) and C.sigma(19,30)==T and C.sigma(T,18)%S[18]==0
    subjects={T}

    def rebuild(s):
        h=s[1]; rows=[(19,30),(T,18),(S[18],h)]
        if h==1:
            assert s[2]==3 and s[3] in par['v3_open']
            bans=(3,) if s[3]==0 else tuple(par['conditional_bans'])
        else:
            bans=()
        for q,e in zip(s[2::2],s[3::2]):
            assert all(q!=p for p,_ in rows) and auth(q)
            if q>=2**64:
                subjects.add(q)
            if e:
                rows.append((q,e))
            else:
                bans=tuple(sorted(set(bans)|{q}))
        return rows, bans

    def check(node,s,rows,bans):
        assert node['scope']==s
        st=C.State(rows,absent=bans)
        assert set(st.bad)==set(bans)
        if 'pivot' in node:
            q=node['pivot']
            if q>=2**64:subjects.add(q)
            assert auth(q) and not st.conflict and q not in st.rows and st.D%q==0
            d,tail=child_domain(rows,bans,q)
            live=list(map(int,d))
            assert node['spectrum']==live and node['tail']==tail
            kids={x['scope'][-1]:x for x in node['children']}
            assert len(kids)==len(node['children']) and set(kids)<=set(live)
            rest=[]
            for g in live:
                ss=s+[q,g]
                if g in kids:
                    v=check(kids[g],ss,d[str(g)],bans)
                    rest.extend(v.get('remaining',[]))
                else:
                    rest.append(ss)
            return dict(scope=s,pivot=q,spectrum=live,tail=tail,closed=not rest,remaining=rest)
        forest=node.get('forest')
        if forest is None:
            assert st.conflict
            return dict(scope=s,closed=True,reason='fixed_state_conflict')
        assert not st.conflict
        roots,edges,head=map(forest.__getitem__,('roots','owners','head'))
        subjects.update(q for q in roots+[p for p,_ in edges] if q>=2**64)
        C.validate_forest(st,roots,edges,head,auth)
        a=C.Forest(st,roots,edges,head).lower()[0]
        b=exact_absence_bound(rows,roots,edges,head,st.bad,B)
        assert a==b and a>B and len(str(a))-1==node['floor'], s
        return dict(scope=s,closed=True,floor=node['floor'],roots=len(roots),owners=len(edges))

    out=[]
    for node in packet['proofs']:
        s=node['scope']
        assert s[:2] in ([18,1],[18,2],[18,4]) and tuple(s) in source
        source.remove(tuple(s))
        out.append(check(node,s,*rebuild(s)))
    assert set(map(int,packet['ecpp']))==subjects
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packet',type=Path,default=HERE/'F18Forest.json')
    a=p.parse_args()
    print(json.dumps(verify(json.loads(a.packet.read_bytes())),sort_keys=True),flush=True)
