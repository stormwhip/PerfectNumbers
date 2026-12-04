"""Default isolated arithmetic, exhaustive only for exact h6 P²/R⁶."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Axis import A,KEY,AXIS
from H6R6Nested import AX,FACT
from LowPacket import child

NAMES=(('H6R6Axis.py','--check','High'),('H6R6Axis.py','--check','Euler'),('H6R6Axis.py','--check','Mid'),
       ('H6R6AWhole.py','4'),('H6R6AWhole.py','6','8'),('H6R6A12Whole.py','10'),('H6R6A12Whole.py','12'),
       ('H6R6Nested.py','2','18','16','14','12','10','--stock'),('H6R6A2LowWhole.py',),('H6R6A2Q4Whole.py',),('H6R6A2Q2Whole.py',))


def combine(xs):
    assert __debug__;cut=set();q=FACT[2][-1];qt,qvs=AX[2];key=KEY+[A,2]
    def add(acc,k):
        assert not acc.intersection(k);acc.update(k)
    for z,k in zip(xs[:3],([24,25,26,28,29,30,32,33],[1,5],[9,13,14,16,17,18,20,21,22])):
        assert (z['scope'],z['owner'],z['initial'],z['tail'],z['excluded'],z['closed'])==(KEY,A,AXIS,67,k,False)
        assert z['remaining']==sorted(set(AXIS)-set(k));add(cut,k)
    for z,k in zip(xs[3:5],([4],[6,8])):
        assert (z['scope'],z['owner'],z['excluded'],z['closed'])==(KEY,A,k,False)
        assert [y['scope'] for y in z['results']]==[KEY+[A,e] for e in k]
        for e,y in zip(k,z['results']):
            tail,axis=AX[e];assert (y['owner'],y['strict_naked_tail'],y['excluded'],y['remaining'],y['closed'])==(FACT[e][-1],tail,axis,[],True)
        add(cut,k)
    for z,k,f in zip(xs[5:7],(10,12),(2609,2662)):
        assert (z['scope'],z['closed'])==(KEY+[A,k],True)
        assert z['roles']==dict(anonymous_exterior=True,anonymous_interior=True,named_exterior=0,other_floor=f);add(cut,[k])
    z=xs[7];qc={10,12,14,16,18};assert (z['scope'],z['owner'],z['strict_naked_tail'],z['initial'],z['excluded'],z['remaining'])==(key,q,qt,qvs,sorted(qc),[2,4,6,8])
    z=xs[8];assert (z['scope'],z['owner'],z['excluded'],z['closed'])==(key,q,[6,8],False);add(qc,[6,8])
    for z,k in zip(xs[9:11],(4,2)):
        assert z['scope']==key+[q,k] and z['closed'] and not z['remaining'] and z['excluded']==z['initial'];add(qc,[k])
    assert sorted(qc)==qvs;add(cut,[2]);assert sorted(cut)==AXIS
    return dict(key=[19,30],scope=KEY,owner=A,strict_naked_tail=67,initial=AXIS,excluded=AXIS,remaining=[],closed=True,downstream_A2=dict(scope=key,owner=q,strict_naked_tail=qt,initial=qvs,excluded=qvs,remaining=[],closed=True),whole_second_cells_closed=[])


def run():
    assert __debug__
    with ThreadPoolExecutor(max_workers=2) as pool:
        runs=[pool.submit(child,*args) for args in reversed(NAMES)]
        xs=[x.result() for x in reversed(runs)]
    return combine(xs)

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6R6WholeReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
