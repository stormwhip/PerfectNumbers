"""Replay exact role-aware h4 deductions at the independently replayed forest complement."""
import argparse
from functools import cache
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
P=HERE.parent
R=P.parent
sys.path[:0]=[str(P/'Continuation/F'),str(R/'ProofTreeV22')]
from Close22 import close_leaf, O
from BigPrime import PrimeRegistry
sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'))
from Recheck import C
sys.path.insert(0,str(P/'Continuation'))
from RemainingObligations import T,S,paths


def verify(previous, packet):
    assert __debug__ and packet['scope']==[18,4] and packet['key']==[19,30]
    baseline={tuple(s):[s] for s in paths(json.loads((P/'LocalFrontier.json').read_bytes())) if s[:2]==[18,4]}
    for z in previous:
        if z['scope'][:2]!=[18,4]:continue
        root=tuple(z['scope'])
        assert baseline[root]==[z['scope']]
        remainder=z.get('remaining',[])
        assert z['closed']==(not remainder)
        assert all(tuple(s[:len(root)])==root and len(s)>len(root) for s in remainder)
        baseline[root]=remainder
    active=sorted(s for v in baseline.values() for s in v)
    assert len(active)==len(set(map(tuple,active)))
    stock=O.owner_registry()
    book=json.loads((HERE/'F18Forest.json').read_bytes())['ecpp']
    @cache
    def auth(q):
        return stock(q) or (str(q) in book and PrimeRegistry({str(q):book[str(q)]})(q))
    O.owner_registry=lambda:auth
    done=[]
    try:
        for record in packet['proofs']:
            s=record['scope']
            assert s in active and s[:2]==[18,4]
            rows={19:30,T:18,S[18]:4}
            for q,e in zip(s[2::2],s[3::2]):
                assert q not in rows and e>0
                rows[q]=e
            state=C.State(list(rows.items()),absent=())
            assert not state.conflict and not state.bad
            hints=record['hints']
            assert hints==sorted(set(hints)) and all(auth(q) for q in (*rows,*hints))
            assert all(state.D%q==0 for q in hints)
            z=close_leaf(rows,s,tuple(hints))
            assert z['scope']==s and z['closed'] is True and z['why']==record['why']
            assert z.get('floor')==record.get('floor') and z.get('targets')==record.get('targets')
            active.remove(s)
            done.append(z)
    finally:
        O.owner_registry=lambda:stock
    return dict(scope=[18,4],closed=not active,closed_exact_scopes=[z['scope'] for z in done],
                remaining_scopes=active,proofs=done)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--predecessor',required=True,type=Path,help='result of a fresh replay of F18Forest.py')
    p.add_argument('--packet',type=Path,default=HERE/'F18Four.json')
    a=p.parse_args()
    print(json.dumps(verify(json.loads(a.predecessor.read_bytes()),json.loads(a.packet.read_bytes())),sort_keys=True),flush=True)
