"""Close exact R⁶/A²/Q² through its H axis and two independent J axes."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Deep import Q,A,KEY,PART,AX,HIGH_OUTPUT
from H6R6Deepest import JAX
from LowPacket import child


def run():
    assert __debug__;k=KEY+[A,2,Q,2];H=PART[2,2][-1];tail,vs=AX[2]
    hi=[e for e in vs if e not in (2,4)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(child,'H6R6Deep.py','2',*map(str,hi));j4=pool.submit(child,'H6R6Deepest.py','4','2','1')
        b=pool.submit(child,'H6R6Deepest.py','2',*map(str,reversed(JAX[2][1])));c=pool.submit(child,'H6R6LastLinear.py')
        q,j,y,z=a.result(),j4.result(),b.result(),c.result()
    assert (q['scope'],q['owner'],q['strict_naked_tail'],q['initial'],q['excluded'],q['remaining'])==(k,H,tail,vs,hi,[2,4])
    J=HIGH_OUTPUT[2][-1];K=HIGH_OUTPUT[4][-1];jt,ja=JAX[2];kt,ka=JAX[4]
    assert (j['scope'],j['owner'],j['strict_naked_tail'],j['initial'],j['excluded'],j['remaining'],j['closed'])==(k+[H,4],K,kt,ka,ka,[],True)
    assert (y['scope'],y['owner'],y['strict_naked_tail'],y['initial'],y['remaining'])==(k+[H,2],J,jt,ja,[2])
    assert sorted(y['excluded']+[2])==ja
    x=k+[H,2,J,2];m=[r for r in y['results'] if r['scope']==x];assert len(m)==1 and m[0]['other_floor']==2604
    assert m[0]['strict_roles']==['exterior_named','other'] and m[0]['counts']['exterior_named']==0
    assert z['scope']==x and z['closed'] and z['closed_interior'] and z['closed_exterior'] and z['raw_floor']==2806 and z['exterior']==[[0,0]]*4 and z['tested']==z['remaining_interior']==0
    return dict(scope=k,owner=H,strict_naked_tail=tail,initial=vs,excluded=vs,remaining=[],closed=True)

if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
