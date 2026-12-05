"""Close two complete f12 cells and refine unrelated exact height partitions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Advance import whole
from Verify import command,subtract
from Progress import JOBS as prior,axis

LATE58=('Part58Low','Part58LowNext','Cut58Q8','Cut58Q4R4','Cut58Q4','Cut58R10',
        'Cut58R68','Cut58R12','Cut58R4','Part58Last')
JOBS={
    'h44':('F/Close44.py',('--check',),'F/Close44Receipt.json',True),
    'h58':('B/Close58.py',('--check',),'B/Close58Receipt.json',True),
    'h60':('B/Close60.py',('--check',),'B/Close60Receipt.json',True),
    'h60deep':('B/Part60Deep.py',('--check',),'B/Part60DeepReceipt.json',True),
    'v30':('Lead/H1ThirtyWhole.py',('--check',),'Lead/H1ThirtyWholeReceipt.json',False),
    'h48hi':('B/H48PaidHigh.py',('--check',),'B/H48PaidHighReceipt.json',False),
    'h48p5':('B/H48FixedFive.py',('--check',),'B/H48FixedFiveReceipt.json',False),
    'h48p8':('B/H48Octic.py',('--check',),'B/H48OcticReceipt.json',False),
    'h48p10':('B/H48Decic.py',('--check',),'B/H48DecicReceipt.json',False),
    'h48p1':('B/H48EulerWhole.py',('--check',),'B/H48EulerWholeReceipt.json',False),
    'h10six':('C/H10Six.py',('--check',),'C/H10SixReceipt.json',False),
    'h10square':('C/H10SquareWhole.py',('--check',),'C/H10SquareWholeReceipt.json',False),
    'h12eight':('C/H12Eight.py',('--check',),'C/H12EightReceipt.json',False),
    'h12square':('C/H12SquareWhole.py',('--check',),'C/H12SquareWholeReceipt.json',False),
    'h16mid':('C/H16MediumChild.py',('--check',),'C/H16MediumChildReceipt.json',False),
    **{k:(f'B/{k}.py',('--check',),f'B/{k}Receipt.json',True) for k in LATE58},
    **{k:(f'A/{k}.py',('--cold','--check'),f'A/{k}Receipt.json',False) for k in
       ('OnlySexticRefinement','OnlySexticGeometryPacket','X8SexticLastThree','X8SexticLastPair','OriginalX8Closure')},
}


def run_bundles(workers):
    def run(job):
        f,args,r,many=job
        z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        if '--cold' in args:assert z['cold'];z['cold']=False
        assert z==json.loads((HERE/r).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(JOBS,ex.map(run,JOBS.values())))


def path(k):return 'Continuation/'+JOBS[k][0]


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells']
    p=c['12,44']; q=p['owner=2']; a=z['h44'];s=[12,44,int(p['owner']),2,int(q['owner']),2]
    assert [a['f'],a['h']]==s[:2] and a['remaining']==[] and a['closed'] and len(a['covered'])==14
    assert a['final']['scope']==s and a['final']['anonymous_euler_abundance'] and a['final']['named_euler_price_floor']==2528
    whole(results,frontier,[12,44],path('h44'))

    p=c['12,58']; q=p['owner=2']; a=z['h58']; s=[12,58,int(p['owner']),2,int(q['owner'])]
    assert a['scope']==s[:2] and a['closed'] and a['whole_closed'] and not a['remaining']
    assert a['primary_owner']==s[2] and a['secondary_owner']==s[4] and p['open']==[2] and q['open']==[2,4,8]
    assert [len(a[k+'_exhausted']) for k in ('primary','secondary','tertiary','fourth','fifth','sixth')]==[27,19,23,8,12,6]
    earlier=('Cut58','Cut58Next',*(k for k,(f,*_) in prior.items() if f.startswith(('B/Cut58','B/Part58','B/H58Third'))))
    assert a['prior_required']==[f'{k}.py --check' for k in (*earlier,*LATE58)]
    assert z['Cut58Q8']['scope']==s+[8] and z['Cut58Q8']['closed']
    assert z['Cut58Q4']['scope']==s+[4] and z['Cut58Q4']['closed']
    assert z['Part58Last']['scope'][:5]==s and z['Part58Last']['scope'][5]==2
    for k in LATE58:assert z[k]['scope'][:2]==s[:2],k
    whole(results,frontier,[12,58],path('h58'))

    p=c['12,60'];q=p['owner=2'];a=z['h60'];b=z['h60deep'];s=[12,60,int(p['owner']),2,int(q['owner'])]
    assert a['scope']==b['scope']==s[:2] and a['closed'] and a['whole_closed'] and a['remaining']==[] and not b['whole_closed']
    assert a['primary_owner']==s[2] and a['secondary_owner']==s[4] and p['open']==[2] and q['open']==[2,4]
    assert q['owner=2']['open']==[2,4,6,8] and q['owner=4']['open']==[2]
    assert b['closed_tertiary']=={'2':[4,6,8],'4':[2]} and b['secondary_remaining']==[2] and b['tertiary_remaining']=={'2':[2]}
    assert [len(a[k+'_exhausted']) for k in ('primary','secondary','tertiary','fourth','fifth')]==[26,19,23,8,11]
    assert a['prior_required']==['Mid.py --accepted','MidNext.py --check','Close60V68.py --check','Close60V1012.py --check',
        'Close60V1.py --check','Close60V4.py --check','Part60V2.py --check','Part60Tight.py --check',
        'Tertiary60.py --accepted','Tertiary60Carrier.py --check','H60Lattice.py --check','Tertiary60Next.py --check',
        'H60LatticeMore.py 2 --check','H60LatticeMore.py 4 --check','Part60Deep.py --check']
    whole(results,frontier,[12,60],path('h60'))

    p=c['18,1']; a=z['v30']; q=p['v3=30']
    assert a['scope']==[18,1,30] and a['closed'] and not a['remaining'] and q['open']==a['prior']==[6]
    assert a['proof']['closed'] and a['proof']['v5']==6 and a['proof']['lower_floor']==2404
    axis(p,[30]); del p['v3=30']; p.setdefault('closed_height_proofs',{})['30']=path('v30')
    results['continuation_proofs']['h1']['remaining']=len(p['open'])

    p=c['12,48']; a=z['h48hi']; assert a['scope']==[12,48] and not a['whole_closed'] and a['owner']==int(p['owner'])
    assert a['parent']==p['open'] and a['excluded']==[14,16,18] and all(t['closed'] for t in a['cases'])
    axis(p,a['excluded']);assert p['open']==a['remaining'];p['proofs'].append(path('h48hi'))
    for e,k in ((1,'h48p1'),(5,'h48p5'),(8,'h48p8'),(10,'h48p10')):
        a=z[k]; assert a['scope']==[12,48,int(p['owner']),e] and a['closed']; axis(p,[e]);p['proofs'].append(path(k))
    assert p['open']==[2,4,6,12]

    p=c['18,10'];a=z['h10six']; assert a['scope']==[18,10,int(p['owner']),6] and a['closed']
    axis(p,[6]);assert p['open']==[2,4];p['proofs'].append(path('h10six'))
    a=z['h10square'];assert a['scope']==[18,10,int(p['owner']),2] and a['closed'] and not a['remaining']
    axis(p,[2]);assert p['open']==[4];p['proofs'].append(path('h10square'))
    p=c['18,12'];a=z['h12eight'];assert a['scope']==[18,12,int(p['owner']),8] and a['closed']
    axis(p,[8]);assert p['open']==[2,4,6];p['proofs'].append(path('h12eight'))
    b=z['h12square'];q=p['owner=2'];assert b['scope']==[18,12,int(p['owner']),2] and b['closed'] and not b['remaining']
    assert b['last_scope']==b['scope']+[int(q['owner']),4] and q['open']==[1,4,6]
    axis(p,[2]);assert p['open']==[4,6];p['proofs'].append(path('h12square'));del p['owner=2']
    p=c['18,16']; q=p['owner=2'];a=z['h16mid']; assert a['scope']==[18,16,int(p['owner']),2]
    assert a['exact_heights_excluded']==[26,34];axis(q,[26,34]); assert len(q['open'])==28;q['proofs'].append(path('h16mid'))
    a,b,d,e,y=(z[k] for k in ('OnlySexticRefinement','OnlySexticGeometryPacket','X8SexticLastThree','X8SexticLastPair','OriginalX8Closure'))
    q=c['2,6']['nested']; h4=q['scopes']['2,719850697,4']; h8=q['scopes']['2,719850697,8']
    for name,old,mid,counts in (('x4',h4,b['x4'],(21,19,17)),('x8',h8,b['x8'],(17,14,10))):
        start=old['sextic_owner']; prior_=a[name]; assert old['remaining']==[6]
        assert mid['scope']==prior_['scope'] and str(mid['sextic_owner'])==str(prior_['sextic_owner'])==start['owner']
        assert len(start['open'])==counts[0] and len(prior_['sextic_remaining'])==counts[1] and len(mid['sextic_remaining'])==counts[2]
        assert set(prior_['sextic_remaining'])<=set(start['open'])
        assert sorted(subtract(set(prior_['sextic_remaining']),mid['extra_closed']))==mid['sextic_remaining']
        start['open']=mid['sextic_remaining'];start['proofs'] += [path('OnlySexticRefinement'),path('OnlySexticGeometryPacket')]
    assert all(t['new_original_exclusions']==[] for t in (a,b,d,e))
    assert d['scope']==e['scope']==b['x8']['scope'] and d['sextic_owner']==e['sextic_owner']==3389
    assert sorted(subtract(set(h8['sextic_owner']['open']),list(map(int,d['exclusions']))))==d['sextic_remaining']==[2,4,8]
    assert sorted(subtract(set(d['sextic_remaining']),list(map(int,e['closure_classes']))))==e['sextic_remaining']==[2]
    cut=(2,719850697,8); assert y['scope']==[2,6,*cut] and y['original_triple']==list(cut) and y['new_original_exclusions']==[list(cut)]
    assert y['closed'] and not (y['sextic_remaining'] or y['primary_remaining']) and y['primary_live']==[1,4,6,9,10,12,13]
    assert e['scope']==y['scope']+[y['primary_owner'],6] and y['sextic_owner']==3389 and y['key']==[19,30]
    frontier['h6_triples_remaining']=sorted(map(list,subtract(set(map(tuple,frontier['h6_triples_remaining'])),[cut])))
    closed=set(map(tuple,results['whole_h6_triples_closed'])); assert cut not in closed
    results['whole_h6_triples_closed']=sorted(map(list,closed|{cut}))
    results.setdefault('whole_h6_triple_proofs',{})['2,719850697,8']=path('OriginalX8Closure')
    del q['scopes']['2,719850697,8']
    return results,frontier
