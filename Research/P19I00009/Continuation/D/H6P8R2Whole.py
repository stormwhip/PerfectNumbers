"""Exact captive W axis only under P⁸/R² (not the historical P²/R²)."""
import json,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherDeep import P,OWN,OUT,JAX
from LowPacket import child


def combine(a,b):
    assert __debug__;q=OWN[8];w=OUT[8][-1];x=[18,6,P,8,q,2];tail,axis=JAX[8]
    assert (a['scope'],a['owner'],a['strict_naked_tail'],a['initial'],a['excluded'],a['remaining'])==(x,w,tail,axis,[6,8,10],[2,4])
    assert len(b)==2
    for k,z in zip((2,4),b):
        y=x+[w,k];assert z['scope']==y and z['closed'] and z['closed_exterior'] and z['closed_interior'] and z['tested']==z['interior_remaining']==0
        u=[t for t in a['results'] if t['scope']==y];assert len(u)==1 and u[0]['other_floor']=={2:2473,4:2661}[k]
        assert u[0]['strict_roles']==['exterior_named','other'] and u[0]['counts']['exterior_named']==0
        if k==2:assert z['raw_floor']==2933 and z['exterior']==[[0,0]]*3
        else:
            assert z['raw_floor']==2703 and z['exterior']==[[0,0],[209,3238],[0,0],[0,0]]
            t=z['scan']['sources'][1];assert z['scan']['closed'] and (t['tail_filtered'],t['tail_retained'])==(87,122)
            assert sum(s['work'] for s in t['scans'])==743348 and not any(s[f] for s in t['scans'] for f in ('guarded','hit_guard','divisors','oversize'))
    return dict(scope=x,owner=w,strict_naked_tail=tail,initial=axis,excluded=axis,remaining=[],closed=True)


def run():
    with ThreadPoolExecutor(max_workers=2) as ex:
        a=ex.submit(child,'H6OtherDeep.py','--price','8','10','8','6','4','2')
        b=ex.submit(child,'H6OtherNestLinear.py','8','2','4','--deep','--scan')
        return combine(a.result(),b.result()['results'])

if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
