"""Typed combination for direct h6 even reductions with optional carrier replay."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherPrimary import P,AXIS,PREV
from LowPacket import child

GROUPS=((20,14,8,4),(18,16,12,10))
CARRIERS=(18,16)


def combine(groups,linear=()):
    assert __debug__;axis=set(AXIS)-PREV;results=[];cut=set();x=[18,6]
    for seq,rec in zip(GROUPS,groups,strict=True):
        assert (rec['scope'],rec['owner'],rec['strict_naked_tail'],rec['initial'],rec['previous_cuts'])==(x,P,78,AXIS,sorted(PREV))
        assert [z['scope'] for z in rec['results']]==[x+[P,e] for e in seq]
        assert rec['excluded']==sorted(z['scope'][-1] for z in rec['results'] if z['closed'])
        for z in rec['results']:
            e=z['scope'][-1];assert e in axis
            if z['closed']:cut.add(e)
            results.append(z)
    assert cut>={14,20}
    for q in linear:
        e=q['scope'][-1];assert q['scope']==x+[P,e] and e not in cut
        if e in CARRIERS:
            raw,coords,paths,drop,work,floor={18:(2780,57,254,15,27116,2780),16:(2703,625,33194,313,471590,2700)}[e]
            assert q['raw_floor']==raw and q['exterior']==[[0,0],[coords,paths],[0,0]] and q['tested']==0
            u=q['scan']['sources'][1];assert (u['tail_filtered'],u['tail_retained'])==(drop,coords-drop)
            assert sum(a['work'] for a in u['scans'])==work
            assert not any(a[f] for a in u['scans'] for f in ('guarded','hit_guard','oversize','divisors'))
        y=[v for v in results if v['scope']==q['scope']];assert len(y)==1;z=y[0]
        assert not z['closed'] and {'exterior_named','other'}<=set(z['strict_roles']) and z['counts']['exterior_named']==0
        if e in CARRIERS:assert z['other_floor']==floor
        assert q['closed'] and q['closed_exterior'] and q['closed_interior'] and q['interior_remaining']==0
        if 'scan' in q:assert q['scan']['closed']
        cut.add(e)
    return dict(scope=x,owner=P,strict_naked_tail=78,initial=AXIS,previous_cuts=sorted(PREV),excluded=sorted(cut),remaining=sorted(axis-cut),closed=False,results=results,linear=list(linear))


def run(carriers=CARRIERS):
    with ThreadPoolExecutor(max_workers=2) as p:
        f=[p.submit(child,'H6OtherPrimary.py','--price',*map(str,g)) for g in GROUPS]
        r=p.submit(child,'H6OtherLinear.py',*map(str,carriers),'--scan') if carriers else None
        a=[v.result() for v in f];b=[] if r is None else [r.result()] if len(carriers)==1 else r.result()['results']
        assert [z['scope'][-1] for z in b]==list(carriers)
    return combine(a,b)

if __name__=='__main__':
    z=run(tuple(map(int,sys.argv[1:]))) if len(sys.argv)>1 else run()
    if len(sys.argv)==1:assert z==json.loads((HERE/'H6OtherPrimaryEvenReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
