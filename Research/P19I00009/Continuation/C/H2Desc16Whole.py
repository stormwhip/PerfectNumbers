"""Cold whole h2 primary exponent 16 from its exact mandatory descendant axis."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,H2Desc16Odd as O,H2Desc16Child as K,H2Desc16Even as E,H2Desc16Carrier4 as M


def verify(s,tag):
    s=json.loads(json.dumps(s));assert s==json.loads((HERE/(tag+'Receipt.json')).read_bytes());return s


def run():
    assert __debug__
    a=verify(D.run(16),'H2Desc16');base=a['scope'];q=a['owner'];assert base==[18,2,206803,16] and a['remaining']==[1,2,4,6]
    b=verify(O.run(),'H2Desc16Odd');c=verify(K.run(),'H2Desc16Child');d=verify(E.run(6),'H2Desc16Even6')
    for e,s in ((1,b),(2,c),(6,d)):assert s['scope']==base+[q,e] and s['closed']
    u=E.run(4);t=M.run();assert u['scope']==t['scope']==base+[q,4] and list(t['targets'])==list(u['linear']['targets'])
    assert not u['closed'] and t['closed'] and t['coordinate_count']==u['linear']['exterior'][1]['coordinates']==700
    spans=t.pop('rows');assert len(spans)==700 and len({tuple(r['coordinates']) for r in spans})==700
    totals={f:sum(z['scan'][f] for z in spans) for f in ('work','guarded','hit_guard','divisors','oversize')}
    assert totals==dict(work=2166430,guarded=0,hit_guard=0,divisors=0,oversize=0)
    t['totals']=totals
    done=sorted(set(a['exact_heights_excluded'])|{1,2,4,6});assert done==a['axis']
    return dict(scope=base,owner=q,axis=a['axis'],tail=a['tail'],exact_heights_excluded=done,remaining=[],child_four=u,child_four_carrier=t,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H2Desc16WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
