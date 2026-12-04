"""Whole exact P12 primary height after disjoint compulsory-axis closure."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherLate import P,OWN,AX
from H6P12Square import J,K,A,KEY
from LowPacket import child

Q=OWN[12];X=[18,6,P,12];W=X+[Q,2]
DIRECT=[1,5,9,13,14,16,17,18,20,21,22,24,25,26]
JAX=list(range(2,23,2))


def anon(z,key,f,bank=None):
    assert z['scope']==key and z['closed'] and z['closed_interior'] and z['closed_exterior']
    assert z['tested']==z['interior_remaining']==0 and z['raw_floor']==f
    # The cold enumerator lists all sources; a proved-impossible role may be
    # omitted from the list, but no emitted source may contain a coordinate.
    if bank is None:assert z['exterior'] and all(x==[0,0] for x in z['exterior'])
    else:
        c,p=z['exterior'][1];assert (c,p)==bank
        if 'polynomials' in z:
            a=z['polynomials'];assert bank==(126,1839) and a['boxes']==4 and a['closed_role'] and not a['pending'];return
        assert z['scan']['closed'];ss=z['scan']['sources'];b=ss[1]
        assert z['exterior'][:1]==[[0,0]] and z['exterior'][2:]==[[0,0]]*(len(ss)-2)
        assert all(s['closed'] and s['coordinates']==0 for i,s in enumerate(ss) if i!=1)
        assert b['closed'] and b['coordinates']==c and b['paths']==p
        assert not any(s[x] for s in b['scans'] for x in ('guarded','hit_guard','oversize','divisors'))


def strict_other(z,key):
    assert z['scope']==key and z['counts']['exterior_named']==0 and z['other_floor']>=2400
    assert {'exterior_named','other'}<=set(z['strict_roles'])


def combine(q,l,j,j6,k,k2):
    assert __debug__;tail,axis=AX[12];assert (q['scope'],q['owner'],q['strict_naked_tail'],q['initial'],q['excluded'],q['remaining'])==(X,Q,tail,axis,DIRECT,[2,4,6,8,10,12])
    assert sorted(z['scope'][-1] for z in q['results'] if z['closed'])==DIRECT
    for v,z,f in zip((4,6,8,10,12),l,(2785,2901,2951,2911,2971)):
        key=X+[Q,v];strict_other(next(o for o in q['results'] if o['scope']==key),key);anon(z,key,f,(89,482) if v==4 else None)
    assert len(l)==5
    assert (j['scope'],j['owner'],j['strict_naked_tail'],j['initial'],j['excluded'],j['remaining'])==(W,J,45,JAX,[v for v in JAX if v not in (2,6)],[2,6])
    assert sorted(z['scope'][-1] for z in j['results'] if z['closed'])==j['excluded']
    key=W+[J,6];strict_other(next(o for o in j['results'] if o['scope']==key),key);anon(j6,key,2760)
    assert (k['scope'],k['owner'],k['strict_naked_tail'],k['initial'],k['excluded'],k['remaining'])==(KEY,K,29,A,A[1:],[2])
    assert sorted(z['scope'][-1] for z in k['results'] if z['closed'])==A[1:]
    key=KEY+[K,2];strict_other(next(o for o in k['results'] if o['scope']==key),key);anon(k2,key,2652,(126,1839))
    return dict(scope=X,owner=Q,strict_naked_tail=tail,initial=axis,excluded=axis,remaining=[],closed=True,
                downstream_q2=dict(scope=W,owner=J,strict_naked_tail=45,initial=JAX,excluded=JAX,remaining=[],closed=True,
                                   downstream_j2=dict(scope=KEY,owner=K,strict_naked_tail=29,initial=A,excluded=A,remaining=[],closed=True)),whole_second_cells_closed=[])


def run():
    with ThreadPoolExecutor(max_workers=2) as ex:
        q=ex.submit(child,'H6OtherLate.py','12','--price')
        l=ex.submit(child,'H6LateLinear.py','12','4','6','8','10','12','--scan')
        j=ex.submit(child,'H6LateDeep.py','12','2','--price')
        j6=ex.submit(child,'H6LateLinear.py','12','2','--deep','6')
        k=ex.submit(child,'H6P12Square.py','--mode','price')
        k2=ex.submit(child,'H6P12K2Bands.py')
        return combine(q.result(),l.result()['results'],j.result(),j6.result(),k.result(),k2.result())

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P12WholeReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
