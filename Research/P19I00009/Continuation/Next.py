"""Cold scoped proof additions after the first abundance-budget checkpoint."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command, subtract


def run_bundles(workers):
    jobs={
        'a24':('A/Frontier.py',('--cold-x24',),False),
        'a36':('A/Frontier.py',('--cold-x36',),False),
        'h66':('F/H66Stage.py',('--check',),True),
        'v42':('Lead/H1BudgetHeights.py',(42,'--check'),False),
        'v46':('Lead/H1BudgetHeights.py',(46,'--check'),False),
        'zero':('E/H1ZeroBudget.py',('--all-frozen','--cold'),False),
        'zero_manifest':('E/H1ZeroBudgetManifest.py',(),False),
        'h8':('C/H8.py',('--check',),False),
        'h8_one':('C/H8EulerAxis.py',('--check',),False),
        'h8_two':('C/H8Square.py',('--check',),False),
        'h8_eight':('C/H8JointSupport.py',('--check',),False),
        'h8_six':('C/H8Low.py',('--check',),False),
    }
    def check(job):
        name,args,lines=job
        out=command(HERE/name,*args,lines=lines)
        return out[-1] if lines else out
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(check,jobs.values())))


def apply(results,frontier,z):
    assert __debug__ and results['key']==frontier['key']==[19,30]
    assert results['status']==frontier['status']=='OPEN'
    seconds=frontier['seconds_remaining']; pending=frontier['refined_cells']
    old=set(map(tuple,frontier['h6_triples_remaining']))
    prior=set(map(tuple,results['whole_h6_triples_closed']))
    assert len(old)==10 and len(prior)==7 and not old&prior and seconds['2']==[6]
    cuts=[]
    for h in (24,36):
        q=z[f'a{h}']; key=(2,719850697,h)
        assert q['scope']==[2,6] and q['status']=='OPEN' and q[f'cold_x{h}']
        assert q['new_original_exclusions']==[list(key)]
        assert set(map(tuple,q['original_remaining']))==subtract(old|prior,[key])
        cuts.append(key)
    frontier['h6_triples_remaining']=sorted(map(list,subtract(old,cuts)))
    results['whole_h6_triples_closed']=sorted(map(list,prior.union(cuts)))
    assert len(frontier['h6_triples_remaining'])==8

    h=z['h66']
    assert (h['f'],h['h'])==(12,66) and 66 in seconds['12'] and not h['whole_cell']
    live=sorted(subtract(set(h['spectrum']),h['closed_heights']))
    assert h['closed_heights']==[1,25,26,28,29,30,32] and live==h['remaining'] and len(live)==17
    pending['12,66']={'coordinate':'forced_owner_exponent','owner':str(h['owner']),
                      'closed':h['closed_heights'],'open':live,'proof':'Continuation/F/H66Stage.py'}

    h1=pending['18,1']
    for height,minimum in ((42,2407),(46,2416)):
        (v,)=z[f'v{height}']
        assert v['scope']==[18,1,height] and v['axis_size']==169 and v['closed'] and not v['remaining']
        assert v['lower_floor']==minimum and v['cutoff']==1103
    h1['open']=sorted(subtract(set(h1['open']),[42,46]))
    h1['proofs'].append('Continuation/Lead/H1BudgetHeights.py')
    results['continuation_proofs']['h1']['remaining']=len(h1['open'])

    m=z['zero_manifest']; original=set(h1['v3=0']['open'])
    assert m['scope']==[18,1,0] and m['axis']=='v5' and m['before']==len(original)==329
    cut=m['closed']; checked_open=m['tested_open']; unknown=m['not_tested']
    assert len(cut)==57 and len(checked_open)==8 and len(unknown)==264
    assert sorted(cut+checked_open)==m['selected']
    assert sorted(subtract(original,m['selected']))==unknown
    assert sorted(subtract(original,cut))==m['remaining']==sorted(checked_open+unknown)
    # Bind the manifest to the actual all-frozen arithmetic run, not merely its expected labels.
    assert z['zero']=={'scope':[18,1,0],'prior':len(original),'closed':cut,'remaining':len(m['remaining'])}
    h1['v3=0'].update(open=m['remaining'],proofs=['Continuation/E/H1FiveNear.py','Continuation/E/H1ZeroBudget.py'])
    del h1['v3=0']['proof']

    h=z['h8']; one=z['h8_one']; two=z['h8_two']; p=int(h['owner'])
    assert h['scope']==[18,8] and 8 in seconds['18'] and h['remaining']==[1,2,6,8]
    assert sorted(subtract(set(h['axis']),h['exact_heights_excluded']))==h['remaining']
    assert one['scope']==[18,8,p,1,3,2] and two['scope']==[18,8,p,2]
    assert all(q['closed'] and not q['remaining'] for q in (one,two))
    eight=z['h8_eight']; assert eight['scope']==[18,8,p,8] and eight['closed'] and eight['proved_absences']==[5,7]
    assert eight['cut']['scope']==eight['scope'] and eight['cut']['closed']
    low=z['h8_six']; assert low['scope']==[18,8] and low['cuts'][0]['scope']==[18,8,p,6]
    extra=low['primary_six_three']
    assert extra['exact_two']['scope']==[18,8,p,6,3,2] and not extra['exact_two']['closed']
    assert extra['exact_four']['scope']==[18,8,p,6,3,4] and extra['exact_four']['closed']
    assert extra['remaining_lower_bound']==6 and extra['high_absent_bases']==[5,7,11]
    pending['18,8']={'coordinate':'forced_owner_exponent','owner':h['owner'],'open':[6],
                     'closed':sorted(h['exact_heights_excluded']+[1,2,8]),
                     'proofs':['Continuation/C/H8.py','Continuation/C/H8EulerAxis.py',
                               'Continuation/C/H8Square.py','Continuation/C/H8JointSupport.py'],
                     'owner=6':{'coordinate':'v3','open':{'exact':[2],'tail_lower':6},
                               'proved_absences':[5,7],'proof':'Continuation/C/H8Low.py'}}
    return results,frontier
