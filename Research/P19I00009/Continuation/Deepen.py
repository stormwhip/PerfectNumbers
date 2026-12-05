"""Bind further exact scoped x4 and f18 owner restrictions; no whole-key credit."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from itertools import product
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Progress import axis

JOBS={
    'x4q4':('A/X4SexticOne.py',('--cold','--check'),'A/X4SexticOneReceipt.json',False),
    'x4q2joint':('A/X4Q2JointThin.py',('--cold','--check'),'A/X4Q2JointThinReceipt.json',False),
    'x4q2u10':('A/X4Q2Ten.py',('--check',),'A/X4Q2TenReceipt.json',False),
    'cupper':('C/UpperTripleExtension.py',('--check',),'C/UpperTripleExtensionReceipt.json',False),
    'c2v16':('C/H2Desc16Whole.py',('--check',),'C/H2Desc16WholeReceipt.json',False),
    'h30':('B/Scoped30Addendum.py',('--check',),'B/Scoped30AddendumInventory.json',False),
    'h34s4':('B/H34SquareFour.py',('--check',),'B/H34SquareFourReceipt.json',False),
}


def run_bundles(workers):
    def run(t):
        f,args,r,many=t;z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        if '--cold' in args:
            assert z['cold'];z['cold']=False
        expected=json.loads((HERE/r).read_bytes())
        if r.endswith('Inventory.json'):expected=expected['expected_addendum_summary']
        assert z==expected,f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];a=z['cupper'];assert a['scope']==[18]
    assert a['exact_scopes_excluded']==[[18,2,206803,46],[18,4,13299301,36]]
    assert [v['scope'] for v in a['cuts'] if v['closed'] and v['triple']['closed']]==a['exact_scopes_excluded']
    for f,h,o,e in a['exact_scopes_excluded']:
        p=c[f'{f},{h}'];assert int(p['owner'])==o;axis(p,[e]);p['proofs'].append('Continuation/C/UpperTripleExtension.py')

    a=z['c2v16'];h=c['18,2'];p=h['owner=16'];s=[18,2,int(h['owner']),16];b=a['child_four_carrier']
    assert a['scope']==s and a['closed'] and not a['remaining'] and a['tail']==p['tail']==28
    assert a['axis']==a['exact_heights_excluded']==sorted(p['open']+p['closed']) and a['owner']==int(p['owner'])
    assert b['scope']==s+[a['owner'],4] and b['closed'] and b['coordinate_count']==700
    t=b['totals'];assert t['work']==2166430 and not any(t[key] for key in ('guarded','hit_guard','divisors','oversize'))
    axis(h,[16]);del h['owner=16'];h['proofs'].append('Continuation/C/H2Desc16Whole.py')

    h=c['2,6']['nested']['scopes']['2,719850697,4']['sextic_owner'];p=h['owner=2'];s=[2,6,2,719850697,4,23280019128724694477380389391,6]
    a=z['x4q4'];assert a['scope']==s and a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    assert a['sextic_owner']==int(h['owner']) and a['sextic_initial']==h['open']==[2,4] and a['sextic_closed']==[4]
    axis(h,[4]);assert a['sextic_remaining']==h['open']==[2];del h['owner=4'];h['proofs'].append('Continuation/A/X4SexticOne.py')

    s+=[25439,2];a=z['x4q2joint'];assert a['scope']==s and a['owners']==[331711,418699] and a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    hs=[p['axes'][str(q)]['open'] for q in a['owners']];assert a['heights']==hs and a['initial']==52
    assert a['cut']==[[10,32],[36,32],[36,38]] and sorted(subtract(set(product(*hs)),list(map(tuple,a['cut']))))==list(map(tuple,a['remaining'])) and len(a['remaining'])==49
    p['joint']=dict(owners=list(map(str,a['owners'])),remaining=a['remaining'],closed=a['cut'],proof='Continuation/A/X4Q2JointThin.py')

    a=z['x4q2u10'];b=p['axes']['331711'];assert a['scope']==s+[331711,10] and 10 in b['open'] and not(a['closed'] or a['new_original_exclusions'])
    cut=[v['height'] for v in a['results'] if v['closed'] and v['scope']==a['scope']+[a['owner'],v['height']]]
    assert len(cut)==11 and sorted(subtract(set(a['live']),cut))==a['remaining']==[6]
    b['owner=10']=dict(owner=str(a['owner']),open=[6],closed=cut,proof='Continuation/A/X4Q2Ten.py')

    a=z['h30'];h=c['12,30'];s=[12,30,h['owner']];live=a['live_scopes']
    assert a['scope']==s[:2] and a['root_remaining']==h['open']==[1,2,12] and a['addendum_cold_replayed'] and not(a['whole_closed'] or a['base_cold_replayed'])
    before=h['live_scopes'];assert len(before)==11 and len(live)==len({tuple(v) for v in live})==9
    assert all(v[:3]==s[:2]+[int(s[-1])] and any(v[:len(b)]==b for b in before) for v in live)
    h['live_scopes']=live;h['proofs']=[h.pop('proof'),'Continuation/B/Scoped30Addendum.py']

    a=z['h34s4'];h=c['12,34'];p=h['owner=2'];q=p['owner=2'];s=[12,34,int(h['owner']),2,int(p['owner']),2,int(q['owner']),4]
    assert a['scope']==s and a['closed'] and not a['remaining'] and a['axis']==[1,2,4,5,6,8,9,10,12,13,14,16,17]
    assert a['fourth_axis']==[1,2,4,5,6,8,9,10,12] and a['fifth_axis']==[1,2,4,5,6,8,9,10]
    direct=[s+[a['owner'],k] for k in a['axis'] if k!=2];b=s+[a['owner'],2,a['fourth']]
    deep=[b+[k] for k in a['fourth_axis'] if k!=2]+[b+[2,a['fifth'],k] for k in a['fifth_axis']]
    assert [v['scope'] for v in a['leaves'] if v['closed']]==direct+deep
    axis(q,[4]);assert q['open']==[2];q['proofs'].append('Continuation/B/H34SquareFour.py')
    return results,frontier
