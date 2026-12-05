"""Bind exact P10 captive Q-axis and reduce its Q² second owner axis to J²."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherLate import P,OWN,AX,EXTRA
from H6P10Daughter import A,F
from LowPacket import child


def strict_other(z,key):
    assert z['scope']==key and z['counts']['exterior_named']==0 and z['other_floor']>=2400
    assert {'exterior_named','other'}<=set(z['strict_roles'])

X=[18,6,P,10];Q=OWN[10];W=X+[Q,2];J=max(EXTRA[10][2]);K=max(F[4]);R=max(EXTRA[10][4]);
JAX=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26]


def bykey(a,k):
    v=[z for z in a['results'] if z['scope']==k];assert len(v)==1;return v[0]


def axis(a,key,owner,naked,initial,rem):
    assert (a['scope'],a['owner'],a['strict_naked_tail'],a['initial'],a['remaining'])==(key,owner,naked,initial,rem)
    assert a['excluded']==sorted(set(initial)-set(rem))


def anon(z,key,f,bank=None):
    assert z['scope']==key and z['closed'] and z['closed_interior'] and z['closed_exterior']
    assert z['tested']==z['interior_remaining']==0 and z['raw_floor']==f
    if bank is None:assert z['exterior'] and all(a==[0,0] for a in z['exterior'])
    else:
        s=z['scan']['sources'];assert len(s)==len(z['exterior']) and z['exterior'][1]==list(bank) and all(z['exterior'][i]==[0,0] for i in range(len(s)) if i!=1)
        assert z['scan']['closed'] and all(a['closed'] for a in s) and (s[1]['coordinates'],s[1]['paths'])==bank
        assert not any(a[k] for a in s[1]['scans'] for k in ('guarded','hit_guard','oversize','divisors'))


def combine(q,qs,q4,q4r2,j,j4,j4k2,js):
    assert __debug__;t,a=AX[10];axis(q,X,Q,t,a,[2,4,6,8,10]);assert len(qs)==3 and len(js)==3
    for e,z,f in zip((6,8,10),qs,(2910,2923,2913)):
        key=X+[Q,e];strict_other(bykey(q,key),key);anon(z,key,f)
    y=X+[Q,4];axis(q4,y,R,14,[2,4,6],[2]);key=y+[R,2];strict_other(bykey(q4,key),key);anon(q4r2,key,2654,(318,9203))
    axis(j,W,J,56,JAX,[2,4,6,8,10]);g=W+[J,4];t,a=A[4];axis(j4,g,K,t,a,[2]);key=g+[K,2];strict_other(bykey(j4,key),key);anon(j4k2,key,2691,(65,243))
    for e,z,f,b in zip((6,8,10),js,(2700,2819,2715),((280,6482),None,(317,6704))):
        key=W+[J,e];strict_other(bykey(j,key),key);anon(z,key,f,b)
    return dict(scope=X,owner=Q,strict_naked_tail=48,initial=AX[10][1],excluded=AX[10][1][1:],remaining=[2],closed=False,
                downstream_q2=dict(scope=W,owner=J,strict_naked_tail=56,initial=JAX,excluded=[e for e in JAX if e!=2],remaining=[2],closed=False),whole_second_cells_closed=[])


def run():
    with ThreadPoolExecutor(max_workers=2) as ex:
        q=ex.submit(child,'H6OtherLate.py','--price','10');j=ex.submit(child,'H6LateDeep.py','--price','10','2')
        qs=ex.submit(child,'H6LateLinear.py','10','6','8','10')
        q4=ex.submit(child,'H6LateDeep.py','--price','10','4');q4r2=ex.submit(child,'H6P10NarrowLinear.py','q4')
        j4=ex.submit(child,'H6P10Daughter.py','4','--mode','price');j4k2=ex.submit(child,'H6P10Daughter.py','4','2','--mode','scan')
        js=ex.submit(child,'H6P10NarrowLinear.py','j')
        return combine(q.result(),qs.result()['results'],q4.result(),q4r2.result(),j.result(),j4.result(),j4k2.result()['results'][0],js.result()['results'])

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P10NarrowReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
