"""Replay arithmetic exclusions on exact fixed-Euler descendants of (18,1)."""
import argparse
from functools import cache
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from F18Four import HERE, P, C, O, PrimeRegistry, close_leaf, T, S


def verify(initial,packet):
    assert __debug__ and packet['key']==[19,30] and packet['scope']==[18,1]
    active={tuple(s) for s in initial}
    assert len(active)==len(initial) and all(s[:2]==(18,1) for s in active)
    stock=O.owner_registry()
    book=json.loads((HERE/'F18Forest.json').read_bytes())['ecpp']
    small=PrimeRegistry({})
    @cache
    def auth(q):
        return small(q) or stock(q) or (str(q) in book and PrimeRegistry({str(q):book[str(q)]})(q))
    O.owner_registry=lambda:auth
    done=[]
    try:
        for record in packet['proofs']:
            s=record['scope']
            assert tuple(s) in active and s[:3]==[18,1,3] and s[3] in (0,6,12,16)
            assert len(s)>6 and len(s)%2==0 and s[4]==5
            rows={19:30,T:18,S[18]:1}
            for q,e in zip(s[2::2],s[3::2]):
                assert q not in rows and (q==3 and e==0 or e>0 and e%2==0)
                if e:rows[q]=e
            state=C.State(list(rows.items()),absent=(3,) if s[3]==0 else (7,11,13,31,43))
            hints=record['hints']
            assert hints==sorted(set(hints)) and all(auth(q) for q in (*rows,*hints))
            assert all(state.D%q==0 for q in hints)
            if record['why']=='fixed':
                # Only an exact fixed-input contradiction is used here.
                assert not hints and (state.conflict or state.bad)
                z=dict(scope=s,closed=True,why='fixed')
            else:
                # Being able to prove a direct contradiction too does not
                # invalidate the independently replayable role proof.
                z=close_leaf(rows,s,tuple(hints))
            assert z['scope']==s and z['closed'] and z['why']==record['why']
            assert z.get('floor')==record.get('floor') and z.get('targets')==record.get('targets')
            done.append(s)
            active.remove(tuple(s))
    finally:
        O.owner_registry=lambda:stock
    return dict(scope=[18,1],initial_scopes=initial,closed_exact_scopes=done,remaining_scopes=sorted(map(list,active)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--predecessor',required=True,type=Path)
    p.add_argument('--packet',type=Path,default=HERE/'F18One.json')
    a=p.parse_args()
    print(json.dumps(verify(json.loads(a.predecessor.read_bytes()),json.loads(a.packet.read_bytes())),sort_keys=True))
