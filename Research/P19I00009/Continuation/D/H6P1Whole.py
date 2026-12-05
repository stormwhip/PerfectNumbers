"""Close exact h6/P¹ by binding the last q²/j²,j⁴ descendants."""
import argparse,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,OWN,AX
from H6P1Last import J,NEXT
from LowPacket import child

JAX=[2,4,8,10,12,14,16,18,22,24,26,28,30,32,36,38,40,42,44,46,50,52,54,56,58,60]
AAX={2:(90,[4,6,10,12,16,18,22,24,28,30,34,36,40,42]),4:(89,[2,8,12,16,18,22,26,28,30,36,38,40,42])}


def combine(narrow,jobs,last):
    assert __debug__;q=OWN[1];t,axis=AX[1];x=[18,6,P,1];key=x+[q,2];ja=set()
    assert (narrow['scope'],narrow['owner'],narrow['strict_naked_tail'],narrow['initial'],narrow['remaining'],narrow['closed'])==(x,q,t,axis,[2],False)
    assert narrow['excluded']==axis[1:] and len(jobs)==2 and len(last)==2
    for b,expect in zip(jobs,(JAX[3:], [8])):
        assert (b['scope'],b['owner'],b['strict_naked_tail'],b['initial'],b['excluded'],b['closed'])==(key,J,121,JAX,expect,False)
        assert not ja.intersection(expect);ja.update(expect)
    for k,b in zip((2,4),last):
        r,vs=AAX[k];a=NEXT[k];assert (b['scope'],b['owner'],b['strict_naked_tail'],b['initial'],b['excluded'],b['remaining'],b['closed'])==(key+[J,k],a,r,vs,vs,[],True)
        assert k not in ja;ja.add(k)
    assert sorted(ja)==JAX
    return dict(scope=x,owner=q,strict_naked_tail=t,initial=axis,excluded=axis,remaining=[],closed=True,downstream_q2=dict(scope=key,owner=J,strict_naked_tail=121,initial=JAX,excluded=JAX,remaining=[],closed=True),whole_second_cells_closed=[])


def run(replay_narrow=False):
    n=child('H6P1Narrow.py') if replay_narrow else json.loads((HERE/'H6P1NarrowReceipt.json').read_bytes())
    with ThreadPoolExecutor(max_workers=2) as ex:
        a=ex.submit(child,'H6P1Deep.py','--price','2',str(J),*map(str,reversed(JAX[3:])))
        b=ex.submit(child,'H6P1Deep.py','--price','2',str(J),'8')
        x=[ex.submit(child,'H6P1Last.py','--price',str(k)) for k in (2,4)]
        return combine(n,(a.result(),b.result()),[q.result() for q in x])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--replay-narrow',action='store_true');a=p.parse_args()
    z=run(a.replay_narrow);assert z==json.loads((HERE/'H6P1WholeReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
