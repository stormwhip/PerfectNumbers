"""Typed arithmetic-only partial P¹ captive-axis closure; not a P¹ exclusion."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,OWN,AX,P1PART
from LowPacket import child


def run():
    assert __debug__;q=OWN[1];tail,axis=AX[1];k=[18,6,P,1];cut=set()
    upper=list(range(12,67,2));a=upper[::2];b=upper[1::2]
    with ThreadPoolExecutor(max_workers=2) as ex:
        f=[ex.submit(child,'H6OtherNested.py','--price','1',*map(str,g)) for g in (a,b,[8])]
        j=[ex.submit(child,'H6P1Deep.py','--price',str(e),str(P1PART[e][-1])) for e in (4,6,10)]
        r=[u.result() for u in f];z=[u.result() for u in j]
    for w,g in zip(r,(a,b,[8])):
        assert (w['scope'],w['owner'],w['strict_naked_tail'],w['initial'],w['excluded'])==(k,q,tail,axis,g)
        assert not cut.intersection(g);cut.update(g)
    for w,e,t,ax in zip(z,(4,6,10),(33,31,17),(list(range(2,17,2)),list(range(2,15,2)),[2,4,6,8])):
        assert (w['scope'],w['owner'],w['strict_naked_tail'],w['initial'],w['excluded'],w['remaining'],w['closed'])==(k+[q,e],P1PART[e][-1],t,ax,ax,[],True)
        assert e not in cut;cut.add(e)
    assert sorted(set(axis)-cut)==[2]
    return dict(scope=k,owner=q,strict_naked_tail=tail,initial=axis,excluded=sorted(cut),remaining=[2],closed=False,whole_second_cells_closed=[])

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P1NarrowReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
