"""Combine disjoint exact R-height children under h6/P⁸."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,OWN,AX
from H6P8R2Whole import combine as combine_r2
from LowPacket import child


def combine(a,w,r4,r6,r8):
    assert __debug__;x=[18,6,P,8];R=OWN[8];tail,axis=AX[8]
    assert (a['scope'],a['owner'],a['strict_naked_tail'],a['initial'],a['excluded'],a['remaining'])==(x,R,tail,axis,[10,12,14,16,18,20],[2,4,6,8])
    assert w['scope']==x+[R,2] and w['closed'] and not w['remaining']
    for h,u,f,roles in ((4,r4,2443,['exterior_named','other']),(6,r6,2564,['exterior_named','other']),(8,r8,2714,['exterior_named','interior','other'])):
        z=[p for p in a['results'] if p['scope']==x+[R,h]];assert len(z)==1 and z[0]['other_floor']==f and z[0]['strict_roles']==roles
        assert z[0]['counts']['exterior_named']==0 and u['scope']==x+[R,h] and u['closed'] and u['tested']==u['interior_remaining']==0
    assert r8['raw_floor']==3184 and r8['exterior']==[[0,0]]*3 and r8['closed_interior'] and r8['closed_exterior']
    for u,raw,geo,drop,left,work in ((r4,2764,[[0,0],[425,6690],[0,0]],214,211,239182),(r6,2748,[[0,0],[957,38030],[0,0],[0,0]],400,557,636360)):
        assert u['raw_floor']==raw and u['exterior']==geo and u['scan']['closed']
        s=u['scan']['sources'][1];assert (s['tail_filtered'],s['tail_retained'])==(drop,left)
        assert sum(t['work'] for t in s['scans'])==work and not any(t[f] for t in s['scans'] for f in ('guarded','hit_guard','oversize','divisors'))
    return dict(scope=x,owner=R,strict_naked_tail=tail,initial=axis,excluded=axis,remaining=[],closed=True,whole_second_cells_closed=[])


def run():
    with ThreadPoolExecutor(max_workers=2) as ex:
        a=ex.submit(child,'H6OtherNested.py','--price','8','20','18','16','14','12','10','8','6','4')
        d=ex.submit(child,'H6OtherDeep.py','--price','8','10','8','6','4','2')
        w=ex.submit(child,'H6OtherNestLinear.py','8','2','4','--deep','--scan')
        r=ex.submit(child,'H6OtherNestLinear.py','8','4','6','--scan')
        r8=ex.submit(child,'H6OtherNestLinear.py','8','8')
        return combine(a.result(),combine_r2(d.result(),w.result()['results']),*r.result()['results'],r8.result())

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P8WholeReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
