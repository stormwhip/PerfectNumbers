"""Additional exact scoped refinements; this packet removes no whole cell."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command
from Progress import axis

JOBS={
    'h6':('D/H6ThreePrimary.py',(),'D/H6ThreePrimaryReceipt.json',False),
    'x4q8':('A/X4SexticTwo.py',('--cold','--check'),'A/X4SexticTwoReceipt.json',False),
    'x4q2':('A/X4Q2PriceCut.py',('--cold','--check'),'A/X4Q2PriceCutReceipt.json',False),
    'x4q2n':('A/X4Q2NestedCut.py',('--cold','--check'),'A/X4Q2NestedCutReceipt.json',False),
    'h14':('F/H14Partial.py',('--check',),'F/H14PartialReceipt.json',True),
}


def run_bundles(workers):
    def run(t):
        f,args,r,many=t;z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        if '--cold' in args:
            assert z['cold'];z['cold']=False
        assert z==json.loads((HERE/r).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];h=c['18,6'];a=z['h6']
    assert a['key']==[19,30] and a['scope']==[18,6] and not a['closed'] and not a['whole_second_cells_closed']
    assert a['strict_naked_tail']==78 and a['owner']==int(h['owner']) and a['initial']==h['open']==[1,4,8,10,12]
    assert a['excluded']==[1,4,8];axis(h,a['excluded']);assert h['open']==a['remaining']==[10,12]
    h['proofs'].append('Continuation/D/H6ThreePrimary.py')
    if 'owner=1' in h:del h['owner=1']

    q=c['2,6']['nested']['scopes']['2,719850697,4']['sextic_owner'];a=z['x4q8'];b=z['x4q2'];s=[2,6,2,719850697,4,23280019128724694477380389391,6]
    assert q['open']==[2,4,8] and a['scope']==s and a['sextic_closed']==[8] and a['sextic_owner']==int(q['owner'])==25439
    assert all(t['key']==[19,30] and t['budget_exponent']==2400 and not t['new_original_exclusions'] for t in (a,b))
    axis(q,[8]);assert q['open']==a['sextic_remaining']==[2,4]
    q['proofs'].append('Continuation/A/X4SexticTwo.py');del q['owner=8']
    assert b['scope']==s+[25439,2] and b['sextic_owner']==25439 and b['sextic_remaining']==[2,4,8]
    assert set(b['branches'])=={'331711','418699'}
    alts={}
    for x,n,m in ((331711,22,11),(418699,36,16)):
        u=b['branches'][str(x)];assert u['scope']==b['scope'] and u['owner']==x and len(u['live'])==n
        v=dict(open=u['live'],closed=[]);axis(v,u['cut']);assert v['open']==u['remaining'] and len(v['open'])==m;alts[str(x)]=v
    a=z['x4q2n'];assert a['scope']==b['scope'] and set(a['branches'])==set(alts)
    assert a['sextic_owner']==25439 and a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    for x,e in ((331711,16),(418699,14)):
        y=a['branches'][str(x)];v=alts[str(x)];assert y['scope']==a['scope'] and y['owner']==x and y['initial']==v['open'] and y['cut']==[e]
        axis(v,y['cut']);assert v['open']==y['remaining']
    q['owner=2']=dict(coordinate='separate_compulsory_owner_axes',axes=alts,
                      proofs=['Continuation/A/X4Q2PriceCut.py','Continuation/A/X4Q2NestedCut.py'])

    a=z['h14'];s=[12,14];p,q=(a[key] for key in ('primary','secondary'))
    assert a['scope']==s and not a['closed'] and '12,14' not in c and 14 in frontier['seconds_remaining']['12']
    left=[]
    for row,k in ((p,'primary_closed'),(q,'nested_closed')):
        v=dict(open=row['spectrum'],closed=[]);axis(v,list(map(int,a[k])));left.append(v['open'])
    assert left==[[2,6,8,10],[1,2,4]] and a['remaining']==[[2,x] for x in left[1]]+[[e] for e in left[0][1:]]
    c['12,14']=dict(coordinate='forced_owner_path',owners=[str(p['owner']),str(q['owner'])],open_paths=a['remaining'],proof='Continuation/F/H14Partial.py')
    return results,frontier
