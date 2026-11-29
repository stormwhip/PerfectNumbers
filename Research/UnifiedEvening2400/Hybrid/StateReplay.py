"""Replay every archived 19,276 positive nested fiber independently of its discovery."""
import sys,gzip,json
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent; R=H.parents[1]; AST=R/'AstraFinalAfternoon2400';sys.path[:0]=[str(AST/'Overnight7ThirtyFour'),str(R/'Session20261126')]
from Recheck import C,B,Recheck,exact_absence_bound,child_domain
T=1176672733;U=244980869729503357305949;Q=90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529

def replay(data):
    assert __debug__;ck=Recheck(data['ecpp'],{});pr=cache(ck.prime);claims=[];used=set()
    for tr in data['trees']:
        rows=list(map(tuple,tr['rows'])); assert rows[0]==(19,276) and rows[1][0]==T
        assert (len(rows)==2 and rows[1][1] in (2,8,28)) or (len(rows)==3 and (rows[1][1],rows[2][0]) in ((16,Q),(28,U)))
        s=C.State(rows);assert not s.conflict and not s.bad and all(pr(q) for q,h in rows)
        assert all(str(h) in child_domain(rows[:i],(),q)[0] for i,(q,h) in enumerate(rows) if i)
        roots=tr['roots'];edges=list(map(tuple,tr['owners']));head=tr['head'];C.validate_forest(s,roots,edges,head,pr)
        used.update(str(q) for q in {z for z,h in rows}|set(roots)|{z for z,pa in edges} if q>=2**64)
        a=C.Forest(s,roots,edges,head).lower()[0];b=exact_absence_bound(rows,roots,edges,head,(),B)
        assert a>B and b>B and min(len(str(a)),len(str(b)))-1==tr['floor'];claims.append((rows[1][1],rows[-1][1] if len(rows)==3 else 0));print('verified',rows[-1],len(roots),len(edges),tr['floor'])
    assert sorted(claims)==[(8,0),(16,2),(16,4),(28,8),(28,12)] and set(data['ecpp'])==used
if __name__=='__main__':replay(json.loads(gzip.decompress((H/'States.json.gz').read_bytes())))
