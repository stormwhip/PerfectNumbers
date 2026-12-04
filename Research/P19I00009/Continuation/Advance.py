"""Fourth exact complement increment; distinct whole and nested certificates."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract


def run_bundles(workers):
    jobs={'h14':('C/H14Whole.py',('--check',),False),
          't60':('B/Tertiary60.py',('--accepted',),True),
          't60carrier':('B/Tertiary60Carrier.py',('--check',),True),
          'z14':('E/H1ZeroLowChain.py',('--check',),False),
          'v36final':('Lead/H1ScaledPositive.py',(36,6,'--cutoff',1801,'--five-scale',125,'--check'),False)}
    jobs.update({part:('D/LowPacket.py',(part,),False) for part in ('h2','h4','h6','emitters')})
    def run(job):
        f,args,lines=job
        z=command(HERE/f,*args,lines=lines)
        if lines:z=z[-1]
        receipt=(f'D/LowPacket{args[0]}Receipt.json' if f=='D/LowPacket.py' else
                 f.removesuffix('.py')+'Receipt.json' if f.startswith(('B/Tertiary60','E/H1ZeroLowChain')) else None)
        if receipt:
            expected=json.loads((HERE/receipt).read_bytes())
            assert z==expected,(f,args)
        return z
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(run,jobs.values())))


def whole(results,frontier,h,script):
    f,s=h; k=f'{f},{s}'
    sec=frontier['seconds_remaining']; sec[str(f)]=sorted(subtract(set(sec[str(f)]),[s]))
    assert h not in results['whole_seconds_closed'] and k in frontier['refined_cells']
    results['whole_seconds_closed']=sorted(results['whole_seconds_closed']+[h])
    results['whole_seconds_proofs'][k]=script
    del frontier['refined_cells'][k]


def exact_layer(z):
    assert z['kind']=='forced_owner_exact_exponents'
    assert sorted(subtract(set(z['initial']),z['excluded']))==z['remaining']
    return dict(coordinate='forced_owner_exponent',owner=str(z['owner']),prior=z['initial'],
                tail=z['strict_naked_tail'],closed=z['excluded'],open=z['remaining'],
                proof='Continuation/D/LowPacket.py')


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    cells=frontier['refined_cells']; secs=frontier['seconds_remaining']
    q=z['h14']; p=cells['18,14']; s=p['owner=2']
    assert q['scope']==[18,14] and q['closed_cells']==[[18,14]]
    assert p['open']==s['open']==[2] and q['primary']['owner']==p['owner'] and q['square']['owner']==s['owner']
    assert not q['primary']['remaining'] and not q['square']['remaining']
    k=[18,14,int(p['owner']),2,int(s['owner']),2]
    assert q['double_square']['scope']==k and q['double_square']['closed_roles']==['other','exterior_named','interior','exterior_unnamed']
    whole(results,frontier,[18,14],'Continuation/C/H14Whole.py')

    for tag in ('h2','h4','h6','emitters'):
        assert z[tag]['key']==[19,30] and z[tag]['whole_second_cells_closed']==[]
    for tag,h,owner,count in (('h2',2,206803,26),('h4',4,13299301,39),('h6',6,1349274194381,14)):
        w,*_=z[tag]['partial_exclusions']; key=f'18,{h}'
        assert key not in cells and h in secs['18'] and w['scope']==[18,h] and w['owner']==owner
        assert len(w['remaining'])==count
        cells[key]=exact_layer(w)
    p,n,q=z['h6']['partial_exclusions']; h=cells['18,6']; Q=4051399901325325820640551937927989723302982337546761
    assert 6 in h['open'] and n['scope']==[18,6,p['owner'],6] and n['owner']==Q and n['remaining']==[2]
    assert q['kind']=='excluded_exact_refinement' and q['scope']==n['scope']+[Q,1] and q['floor']==2529 and 1 in n['excluded']
    h['owner=6']=exact_layer(n);h['owner=6']['coordinate']='secondary_forced_owner_exponent'
    (r,)=z['emitters']['partial_exclusions']
    assert r['kind']=='excluded_anonymous_exterior_emitter_sources' and r['scope']==n['scope']+[Q,2]
    assert r['sources']==['disjoint_from_unpaid_blocks','Phi_3_of_Q'] and r['remaining']==['Phi_19_of_T']
    h['owner=6']['owner=2']={'coordinate':'anonymous_exterior_emitter_source','closed':r['sources'],
                              'open':r['remaining'],'proof':'Continuation/D/LowPacket.py'}

    h=cells['12,60']; t=h['owner=2']; a=z['t60']; b=z['t60carrier']
    assert a['scope']==b['scope']==[12,60,int(h['owner']),2] and not a['whole_closed'] and not b['closed']
    assert str(a['secondary_owner'])==t['owner'] and a['secondary_remaining']==t['open']==[2,4,8]
    for q,owner,cut in ((2,3531409562053,[]),(4,1973499616798736848621,[6,8]),(8,3531409562053,[4,8,10,12])):
        x=a['children'][str(q)]; assert x['tertiary_owner']==owner
        assert sorted(subtract(set(x['spectrum']),x['closed_heights']))==x['remaining']
        remain=sorted(subtract(set(x['remaining']),cut)); assert remain==b['by_secondary'][str(q)]
        t[f'owner={q}']={'coordinate':'tertiary_forced_owner_exponent','owner':str(owner),'prior':x['spectrum'],
                        'closed':sorted(x['closed_heights']+cut),'open':remain,
                        'proofs':['Continuation/B/Tertiary60.py','Continuation/B/Tertiary60Carrier.py']}

    q=z['z14']; p=cells['18,1']['v3=0']
    assert q['scope']==[18,1,0] and q['axis']=='v5' and q['parent']==p['open']==list(range(2,40,2))
    p['open']=sorted(subtract(set(p['open']),q['closed'])); assert p['open']==q['remaining']==list(range(2,30,2))
    p['proofs'].append('Continuation/E/H1ZeroLowChain.py')

    h1=cells['18,1']; p=h1['v3=36']; q=z['v36final']
    assert q['scope']==[18,1,36] and q['five_scale']==125 and q['cutoff']==1801
    assert len(q['axis'])==p['prior']==172 and q['tail']==p['tail']==1350
    assert [(r['v5'],r['closed'],r['lower_floor']) for r in q['results']]==[(6,True,2400)]
    assert p['open']==[6] and not subtract(set(p['open']),[6])
    h1['open']=sorted(subtract(set(h1['open']),[36]))
    assert h1['open']==[0,6,12,16,18,30]
    h1.setdefault('closed_height_proofs',{})['36']=[*p['proofs'],'Continuation/Lead/H1ScaledPositive.py']
    del h1['v3=36']
    return results,frontier
