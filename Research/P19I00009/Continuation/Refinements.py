"""Additional typed nested cuts and f18 whole-cell reductions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Advance import whole


def run_bundles(workers):
    jobs={'h8':('C/H8Whole.py',('--check',),'C/H8WholeReceipt.json',False),
          'd6':('D/H6P6Whole.py',('--check',),'D/H6P6WholeReceipt.json',False),
          'b60':('B/Tertiary60Next.py',('--check',),'B/Tertiary60NextReceipt.json',True),
          'b60x2':('B/H60LatticeMore.py',(2,'--check'),'B/H60LatticeMore2Receipt.json',True),
          'b60x4':('B/H60LatticeMore.py',(4,'--check'),'B/H60LatticeMore4Receipt.json',True),
          'zero12':('E/H1ZeroForcedFive.py',('--check',),'E/H1ZeroForcedFiveReceipt.json',False),
          'h66car':('F/H66Residual.py',('check-carrier',),'F/H66CarrierReceipt.json',True),
          'v3=30':('Lead/H1ScaledPositive.py',(30,6,10,12,16,22,30,40,42,46,48,52,58,60,72,76,78,82,90,
                    '--cutoff',1801,'--five-scale',125,'--check'),None,False),
          'v3=16':('Lead/H1BudgetHeights.py',(16,'--check'),None,False)}
    def run(job):
        f,args,r,many=job
        v=command(HERE/f,*args,lines=many)
        if many:v=v[-1]
        if r:assert v==json.loads((HERE/r).read_bytes()),f
        return v
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(run,jobs.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells']
    a=z['h8']; p=c['18,8']
    assert a['scope']==[18,8] and a['closed_cells']==[[18,8]] and a['primary']['owner']==p['owner']
    assert a['primary']['remaining']==[] and p['open']==[6] and a['final_primary_height']==6
    assert a['split_prime']==3 and a['excluded_exact']==[4]
    base=[18,8,int(p['owner']),6]
    t=a['terminal_roles']; assert [x['scope'] for x in t]==[base+[3,2],base]
    assert [(x['three_exact'],x['three_at_least']) for x in t]==[(2,2),(None,6)]
    assert all(x['closed_roles']==['other','exterior_named','interior','exterior_unnamed'] for x in t)
    whole(results,frontier,[18,8],'Continuation/C/H8Whole.py')

    a=z['d6']; p=c['18,6']; q=p['owner=6']; r=q['owner=2']
    assert a['key']==[19,30] and a['kind']=='excluded_exact_refinement' and a['whole_second_cells_closed']==[]
    assert a['scope']==[18,6,int(p['owner']),6] and a['owner']==int(q['owner'])
    assert a['remaining']==[] and a['strict_naked_tail']==q['tail'] and a['axis']==q['prior']
    assert q['open']==[2] and r['open']==['Phi_19_of_T'] and r['closed_interior']['role']=='interior_unnamed_linear_euler'
    assert a['square']['scope']==a['scope']+[a['owner'],2] and a['square']['roles']==['other','exterior_named','interior','exterior_unnamed']
    p['open']=sorted(subtract(set(p['open']),[6])); assert len(p['open'])==13
    p['closed']=sorted(p['closed']+[6]); p['closed_height_proofs']={'6':'Continuation/D/H6P6Whole.py'}
    del p['owner=6']

    a=z['b60']; p=c['12,60']; q=p['owner=2']
    assert a['scope']==[12,60,int(p['owner']),2] and not a['closed'] and q['open']==[2,4]
    for h,cut in ((2,[12,14,16,18]),(4,[1,5,9,13])):
        p=q[f'owner={h}']; p['open']=sorted(subtract(set(p['open']),cut)); assert p['open']==a['by_secondary'][str(h)]
        p['closed']=sorted(p['closed']+cut); p['proofs'].append('Continuation/B/Tertiary60Next.py')
    for h,u,tag in ((2,10,'b60x2'),(4,4,'b60x4')):
        a=z[tag]; p=q[f'owner={h}']
        assert a['scope']==[12,60,int(c['12,60']['owner']),2,int(q['owner']),h,int(p['owner']),u]
        assert a['tertiary_closed'] and not a['secondary_closed'] and not a['remaining']
        p['open']=sorted(subtract(set(p['open']),[u])); assert p['open']==a['tertiary_remaining']
        p['closed']=sorted(p['closed']+[u]); p['proofs'].append('Continuation/B/H60LatticeMore.py')

    a=z['zero12']; p=c['18,1']['v3=0']
    assert a['scope']==[18,1,0] and a['axis']=='v5' and a['parent']==p['open']
    assert a['closed']==[26,28] and [v['v5'] for v in a['rows'] if v['closed']]==[28,26]
    p['open']=sorted(subtract(set(p['open']),a['closed'])); assert p['open']==a['remaining']==list(range(2,26,2))
    p['proofs'].append('Continuation/E/H1ZeroForcedFive.py')

    a=z['h66car']; p=c['12,66']; q=p['owner=2']
    assert p['open']==q['open']==[2] and a['scope']==[12,66,int(p['owner']),2,int(q['owner']),2]
    assert not a['closed'] and a['remaining_roles']==['free_exterior']
    assert a['phi13']['closed'] and a['phi13']['unresolved']==0 and a['phi67']['complete'] and a['phi67']['open']==0
    q['owner=2']={'coordinate':'anonymous_exterior_emitter_source','closed':['Phi_13','Phi_67'],
                   'open':a['remaining_roles'],'proof':'Continuation/F/H66Residual.py'}

    h=c['18,1']; p=h['v3=30']; a=z['v3=30']
    assert a['scope']==[18,1,30] and a['cutoff']==1801 and a['five_scale']==125 and a['tail']==p['tail']
    assert [r['v5'] for r in a['results']]==p['open'] and len(a['axis'])==p['prior']
    p['open']=sorted(subtract(set(p['open']),[r['v5'] for r in a['results'] if r['closed']]))
    assert p['open']==[6,12]; p['proofs'].append('Continuation/Lead/H1ScaledPositive.py')
    (a,)=z['v3=16']; assert a['scope']==[18,1,16] and a['axis_size']==174 and a['tail']==1372 and not a['closed']
    assert 16 in h['open'] and 'v3=16' not in h and len(set(a['remaining']))==len(a['remaining'])==65
    h['v3=16']={'coordinate':'v5','prior':174,'tail':1372,'open':a['remaining'],
                'proof':'Continuation/Lead/H1BudgetHeights.py'}
    return results,frontier
