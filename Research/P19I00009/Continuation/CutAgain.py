"""Exact f=12 h=24 closure and further fixed-Euler v3=18 bounds."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command
from Advance import whole
from Progress import axis

JOBS={
    'h24':('B/Close24.py','B/Close24Receipt.json',True),
    'v3_18':('Lead/H1EighteenHigh.py','Lead/H1EighteenHighReceipt.json',False),
}


def run_bundles(workers):
    def run(t):
        f,r,many=t; z=command(HERE/f,'--check',lines=many)
        if many:z=z[-1]
        assert z==json.loads((HERE/r).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];s=[12,24];a=z['h24']
    assert a['scope']==s and a['whole_closed'] and a['owner_spectrum']==[2,4,6] and not a['remaining']
    assert a['secondary_scope']==s+[a['owner'],2] and a['secondary_spectrum']==[2] and not a['secondary_remaining']
    assert '12,24' not in c;c['12,24']={};whole(results,frontier,s,'Continuation/B/Close24.py')
    g=c['18,1']['v3=18'];a=z['v3_18']
    assert len(g['open'])==35 and a['scope']==[18,1,18] and a['tail']==1370 and a['axis_size']==174
    assert a['cutoff']==1409 and a['five_scale']==125 and len(a['closed'])==12
    assert sorted(t['v5'] for t in a['results'] if t['closed'])==a['closed'];axis(g,a['closed'])
    assert len(g['open'])==23;g['proofs'].append('Continuation/Lead/H1EighteenHigh.py')
    return results,frontier
