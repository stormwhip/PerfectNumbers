"""Further exact scoped partitions; does not remove any second cell."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract

JOBS={
    'h48':('B/H48High.py',('--check',),'B/H48HighReceipt.json',True),
    'h44':('F/H44.py',('--check',),'F/H44Receipt.json',True),
    'h16':('C/H16Child.py',('--check',),'C/H16ChildReceipt.json',False),
    'h16s':('C/H16ChildSupport.py',('--check',),'C/H16ChildSupportReceipt.json',False),
    'h16t':('C/H16Twenty.py',('--check',),'C/H16TwentyReceipt.json',False),
    'h16high':('C/H16HighChild.py',('--check',),'C/H16HighChildReceipt.json',False),
    'd6p':('D/H6Nested.py',(2,'--check-p2'),'D/H6P2Receipt.json',False),
    'd6w':('D/H6P2R2Partial.py',(),'D/H6P2R2PartialReceipt.json',False),
    'h44last':('F/H44Last.py',('--check','--carrier',3),'F/H44LastReceipt.json',True),
    'h12':('C/H12High.py',('--check',),'C/H12HighReceipt.json',False),
    'h12sq':('C/H12SquareHigh.py',('--check',),'C/H12SquareHighReceipt.json',False),
    'h12double':('C/H12DoubleWhole.py',('--check',),'C/H12DoubleWholeReceipt.json',False),
    'h10':('C/H10EulerWhole.py',('--check',),'C/H10EulerWholeReceipt.json',False),
    'x4only':('A/X4OnlySextic.py',('--cold','--check'),'A/X4OnlySexticReceipt.json',False),
    'xbase':('A/JanuaryTypedExtension.py',('--cold','--check'),'A/JanuaryTypedExtensionReceipt.json',False),
    'xfar':('A/SquareFarExtension.py',('--cold','--check'),'A/SquareFarExtensionReceipt.json',False),
    'xmore':('A/TypedExtensionFollowOn.py',('--cold','--check'),'A/TypedExtensionFollowOnReceipt.json',False),
    'v30':('Lead/H1ScaledPositive.py',(30,6,12,'--cutoff',1801,'--five-scale',4096,'--check'),None,False),
}
for name in ('Cut58Carrier','Cut58V6','Cut58V1','Cut58V4','Cut58V10','Part58V2',
             'Part58V2Four','Part58V2FourNext','H58Third','Cut58Q6'):
    JOBS[name]=(f'B/{name}.py',('--check',),f'B/{name}Receipt.json',True)


def run_bundles(workers):
    def run(job):
        f,args,r,many=job
        v=command(HERE/f,*args,lines=many)
        if many:v=v[-1]
        if '--cold' in args:
            assert v['cold'];v['cold']=False
        if r:assert v==json.loads((HERE/r).read_bytes()),f
        return v
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(JOBS,ex.map(run,JOBS.values())))


def proof(tag):
    return 'Continuation/'+JOBS[tag][0]


def axis(p,y):
    p['closed']=sorted(set(p.get('closed',()))|set(y))
    p['open']=sorted(subtract(set(p['open']),y))


def node(owner,open_,proofs,**extra):
    return dict(coordinate='forced_owner_exponent',owner=str(owner),open=open_,proofs=[proof(k) for k in proofs],**extra)


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells']
    a=z['h48']; assert a['scope']==[12,48] and not a['whole_closed'] and '12,48' not in c
    assert len(a['axis'])==30 and sorted(subtract(set(a['axis']),a['closed_heights']))==a['remaining']
    c['12,48']=node(a['owner'],a['remaining'],['h48'],closed=a['closed_heights'],tail=a['tail'])

    a=z['h44']; t=a['primary']; p=t['owner']; q=a['secondary']['2']; r=a['secondary']['4']
    assert [a['f'],a['h']]==[12,44] and not a['whole_cell'] and a['remaining']==[[2,2]]
    assert subtract(set(t['spectrum']),a['primary_closed'])=={2}
    assert subtract(set(q['split']['spectrum']),q['closed'])=={2} and set(r['split']['spectrum'])==set(r['closed'])
    c['12,44']=node(p,[2],['h44'],closed=a['primary_closed'],tail=t['first_unaffordable'])
    x=node(q['split']['owner'],[2],['h44'],closed=q['closed'],tail=q['split']['first_unaffordable']);c['12,44']['owner=2']=x
    b=z['h44last']; assert b['scope']==[12,44,p,2,int(x['owner']),2] and not b['closed']
    assert b['named_nonlinear_excluded'] and b['interior']==b['named']==0 and b['carrier']['3']['complete'] and b['carrier']['3']['open']==0
    assert b['open_roles']==['free_exterior','carrier_13','carrier_45']
    x['owner=2']=dict(coordinate='euler_source_role',open=b['open_roles'],proof=proof('h44last'))

    p=c['12,58']; a=z['Cut58Carrier']; s=[12,58,int(p['owner'])]
    assert a['scope']==s[:2] and a['owner']==s[-1] and not a['whole_closed']; axis(p,a['closed_heights'])
    assert p['open']==a['remaining']
    for e,k in ((6,'Cut58V6'),(1,'Cut58V1'),(4,'Cut58V4'),(10,'Cut58V10')):
        a=z[k]; assert a['scope']==s+[e] and a['closed'] and not a['whole_closed']; axis(p,[e]);assert p['open']==a['primary_remaining']
    assert p['open']==[2]
    tags=['Cut58Carrier','Cut58V6','Cut58V1','Cut58V4','Cut58V10'];p['proofs'] += [proof(k) for k in tags]
    tags=['Part58V2','Part58V2Four','Part58V2FourNext']; a=z[tags[0]]
    q=node(a['secondary_owner'],a['secondary_remaining'],tags+['H58Third','Cut58Q6'],closed=a['secondary_closed']); p['owner=2']=q
    for k in tags[1:]:
        b=z[k]; assert b['secondary_owner']==a['secondary_owner']; axis(q,b['secondary_closed']); assert q['open']==b['secondary_remaining']
    assert all(z[k]['scope']==s+[2] and not (z[k]['closed'] or z[k]['whole_closed']) for k in tags)
    t=z['H58Third']; b=z['Cut58Q6']; expect=s+[2,int(q['owner']),6]
    assert t['scope']==b['scope']==expect and t['tertiary_remaining']==[2] and not t['closed'] and b['closed']
    axis(q,[6]); assert q['open']==[2,4,8]

    p=c['18,16']; a=z['h16']; b=z['h16s']; d=z['h16t']; s=[18,16,int(p['owner']),2]
    assert p['open']==[2] and a['scope']==b['scope']==s and a['owner']==b['owner']==17569
    assert d['scope']==s+[17569,20] and d['closed'] and set(d['closed_roles'])=={'interior','other','exterior_named','exterior_unnamed'}
    y=sorted(subtract(set(a['remaining']),b['excluded_exact']+[20])); assert len(a['axis'])==62 and len(y)==33
    m=z['h16high']; assert m['scope']==s and m['exact_heights_excluded']==[44,56,60]
    y=sorted(subtract(set(y),m['exact_heights_excluded'])); assert len(y)==30
    p['owner=2']=node(17569,y,['h16','h16s','h16t','h16high'],tail=a['tail'],closed=sorted(subtract(set(a['axis']),y)))

    p=c['18,6']; a=z['d6p']; b=z['d6w']; s=[18,6,int(p['owner']),2]
    assert 2 in p['open'] and a['scope']==s and not a['closed'] and len(a['axis'])==12 and len(a['remaining'])==8
    assert b['scope']==s+[a['owner'],2] and b['whole_second_cells_closed']==[] and b['key']==[19,30] and 2 in a['remaining']
    assert sorted(subtract(set(b['initial']),b['excluded']))==b['remaining']==[4]
    p['owner=2']=node(a['owner'],a['remaining'],['d6p'],tail=a['tail'],closed=sorted(subtract(set(a['axis']),a['remaining'])))
    p['owner=2']['owner=2']=node(b['owner'],b['remaining'],['d6w'],tail=b['strict_naked_tail'],closed=b['excluded'])

    p=c['18,12']; a=z['h12']; b=z['h12sq']; s=[18,12,int(p['owner'])]
    assert a['scope']==s[:2] and int(a['owner'])==s[-1] and a['exact_heights_excluded']==[10,12]
    assert b['scope']==s+[2]; axis(p,a['exact_heights_excluded']); assert p['open']==[2,4,6,8]
    p['proofs'].append(proof('h12'))
    q=node(b['owner'],b['remaining'],['h12sq','h12double'],closed=b['exact_heights_excluded']);p['owner=2']=q
    d=z['h12double']; assert d['scope']==s+[2,int(q['owner']),2] and d['closed'] and not d['remaining']
    axis(q,[2]); assert q['open']==[1,4,6]

    p=c['18,10']; a=z['h10']; s=[18,10,int(p['owner']),1]
    assert a['scope']==s and a['closed'] and a['remaining']==[]
    axis(p,[1]); assert p['open']==[2,4,6];p['proofs'].append(proof('h10'))

    a=z['xbase']; f=z['xfar']; b=z['xmore']; d=z['x4only']
    assert all(v['new_original_exclusions']==[] for v in (a,f,b,d))
    h6=c['2,6']['nested']['scopes']
    for e,k in ((4,'x4'),(8,'x8')):
        p=h6[f'2,719850697,{e}']; t=a[k]; u=b[k]; s=[2,6,2,719850697,e]
        assert t['original_scope']==u['original_scope']==s and t['owner']==u['owner']
        for stage,clear in ((t,t['closed_primary']),(u,u.get('additional_closed_primary',[]))):
            p['remaining']=sorted(subtract(set(p['remaining']),clear)); assert p['remaining']==stage['remaining_primary']
            p['closed_descendants'].extend(s+[t['owner'],x] for x in clear)
        p['follow_on_proofs']=[proof(k) for k in ('xbase','xfar','xmore')]
        if e==4:
            assert f['scope']==s+[t['owner'],2] and d['scope']==s and d['owner']==t['owner']
            assert d['additional_primary_closed']==[2] and d['sextic_counts']==[54,40,21] and d['sextic_owner']==25439
            assert len(u['square_residual_scopes'])==1 and u['square_residual_scopes'][0]['pair']==[2,2]
            p['remaining']=sorted(subtract(set(p['remaining']),[2])); assert p['remaining']==d['remaining_primary']==[6]
            p['closed_descendants'].append(s+[t['owner'],2]); p['follow_on_proofs'].append(proof('x4only'))
            p['sextic_owner']=node(d['sextic_owner'],d['sextic_remaining'],['x4only'])
        else:
            assert t['sextic_owner']==u['sextic_owner']==3389
            assert sorted(subtract(set(t['sextic_remaining']),u['sextic_extra_closed']))==u['sextic_remaining']
            p['sextic_owner']=node(u['sextic_owner'],u['sextic_remaining'],['xbase','xmore'])
    p=c['18,1']['v3=30']; a=z['v30']; assert a['scope']==[18,1,30] and a['five_scale']==4096
    assert [r['v5'] for r in a['results']]==p['open']; p['open']=sorted(subtract(set(p['open']),[r['v5'] for r in a['results'] if r['closed']]))
    assert p['open']==[6]
    return results,frontier
