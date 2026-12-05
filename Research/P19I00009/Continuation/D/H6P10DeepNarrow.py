"""Exhaust exact deepest K-axis except K12 in the last P10 Q²/J² scope."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P10Narrow import W,J,axis,bykey,anon,strict_other
from H6P10LastAxis import K,AX
from LowPacket import child

X=W+[J,2];A=list(range(2,41,2));HIGH=list(range(14,41,2))


def combine(k,k8,k10,a4,a6,a6lo,a2,r4,r6,r10,k6):
    assert __debug__;axis(k,X,K,84,A,[2,4,6,8,10,12]);assert k['excluded']==HIGH
    assert sorted(z['scope'][-1] for z in k['results'] if z['closed'])==HIGH
    for e,z,f,geo in ((8,k8,2734,(60,286)),(10,k10,2770,None)):
        key=X+[K,e];strict_other(bykey(k,key) if e==8 else bykey(k6,key),key);anon(z,key,f,geo)
    for e,z,rem in ((4,a4,[]),(6,a6,[2]),(2,a2,[4,6,10])):
        p,t,v=AX[e];axis(z,X+[K,e],p,t,v,rem)
        assert z['closed']==(not rem) and z['bans']==([5,11] if e==6 else [5,7])
    key=X+[K,6,AX[6][0],2];strict_other(bykey(a6,key),key);anon(a6lo,key,2820)
    y=X+[K,2,AX[2][0]]
    for e,z,f in ((4,r4,2647),(6,r6,2746),(10,r10,2744)):
        key=y+[e];strict_other(bykey(a2,key),key)
        if e==4:
            assert z['scope']==key and z['closed'] and z['closed_exterior'] and z['closed_interior'] and z['tested']==z['interior_remaining']==0
            assert z['raw_floor']==f and z['exterior']==[[0,0],[282,9435],[0,0]] and z['polynomials']==dict(boxes=88,verified=176,pending=[],roots=0,closed_role=True)
        else:anon(z,key,f)
    z=bykey(k,X+[K,12]);strict_other(z,X+[K,12]);return dict(scope=X,owner=K,strict_naked_tail=84,initial=A,excluded=[a for a in A if a!=12],remaining=[12],closed=False,whole_second_cells_closed=[])


def complete(z,last):
    assert __debug__;axis(z,X,K,84,A,[12]);assert not z['closed'];anon(last,X+[K,12],2669,(876,49537))
    return z|dict(excluded=A,remaining=[],closed=True)


def child_result(name,*args):return child(name,*args)['results'][0]


def run():
    d='H6P10Daughter.py';t='H6P10LastAxis.py'
    with ThreadPoolExecutor(max_workers=2) as ex:
        k=ex.submit(child,d,'2',*map(str,reversed(HIGH)),'12','8','--alt','--mode','price');k8=ex.submit(child_result,d,'2','8','--alt','--mode','scan');k10=ex.submit(child_result,d,'2','10','--alt','--mode','linear')
        a4=ex.submit(child,t,'4','--mode','price');a6=ex.submit(child,t,'6','--mode','price');alo=ex.submit(child_result,t,'6','2','--mode','linear')
        a2=ex.submit(child,t,'2','--mode','price');r4=ex.submit(child,'H6P10R4Bands.py');r6=ex.submit(child_result,t,'2','6','--mode','linear');r10=ex.submit(child_result,t,'2','10','--mode','linear');k6=ex.submit(child,d,'2','6','10','--alt','--mode','price')
        return combine(*(q.result() for q in (k,k8,k10,a4,a6,alo,a2,r4,r6,r10,k6)))

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P10DeepNarrowReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
