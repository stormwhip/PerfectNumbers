"""Additional isolated exact covers after the third partition layer."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract


def run_bundles(workers):
    jobs={
        'h60p4':('B/Close60V4.py',('--check',),True),
        'h60p2':('B/Part60V2.py',('--check',),True),
        'h60tight':('B/Part60Tight.py',('--check',),True),
        'zadvance':('E/H1ZeroAdvance.py',('--check',),False),
        'zfive':('E/H1ZeroFiveAxisReplay.py',('--check',),False),
        'zfivecover':('E/H1ZeroFiveAxisReplay.py',('--manifest',),False),
        'z65':('E/H1Zero65.py',('--check',),False),
        'z30':('E/H1Zero30.py',('--check',),False),
        'z19':('E/H1Zero19.py',('--check',),False),
        'h20':('C/H20Whole.py',('--check',),False),
        'h66p2':('F/H66P2.py',('--check',),True),
        'v30':('Lead/H1BudgetHeights.py',(30,'--check'),False),
        'v18':('Lead/H1BudgetHeights.py',(18,'--check'),False),
        'v30more':('Lead/H1BudgetRefine.py',(30,18,36,66,70,88,96,100,102,106,108,118,126,130,138,142,'--check'),False),
        'v36':('Lead/H1Budget36.py',('--cutoff',2401,40,42,46,'--check'),False),
        'v36five':('Lead/H1GenericVectors.py',(36,30,'--check'),False),
        'v36last':('Lead/H1GenericVectors.py',(36,12,16,'--cutoff',1801,'--check'),False),
    }
    def run(job):
        f,args,many=job
        raw=command(HERE/f,*args,lines=many)
        return raw[-1] if many else raw
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(run,jobs.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    refined=frontier['refined_cells']; h1=refined['18,1']
    q=z['h20']; p=refined['18,20']; square=p['owner=2']
    assert q['scope']==[18,20] and q['closed_cells']==[[18,20]]
    assert q['primary']['owner']==p['owner'] and q['square']['owner']==square['owner']
    assert p['open']==square['open']==[2] and not q['primary']['remaining'] and not q['square']['remaining']
    assert q['double_square']['scope']==[18,20,int(p['owner']),2,int(square['owner']),2]
    assert q['double_square']['closed_roles']==['other','exterior_named','interior','exterior_unnamed']
    seconds=frontier['seconds_remaining']; seconds['18']=sorted(subtract(set(seconds['18']),[20]))
    cuts=results['whole_seconds_closed']; assert [18,20] not in cuts
    results['whole_seconds_closed']=sorted(cuts+[[18,20]])
    results.setdefault('whole_seconds_proofs',{})['18,20']='Continuation/C/H20Whole.py'
    del refined['18,20']
    assert h1['coordinate']==['v3'] and all(i in h1['open'] for i in (30,36))
    q=z['h60p4']; h=refined['12,60']
    assert q['scope']==[12,60] and q['status']=='OPEN' and not q['whole_closed']
    assert str(q['primary_owner'])==h['owner'] and q['closed_heights']==[4]
    assert q['secondary_spectrum']==[1,2,4,5,6,8,9,10,12,13,14]
    h['open']=sorted(subtract(set(h['open']),q['closed_heights'])); assert h['open']==q['remaining']==[2]
    h['closed']=sorted(h['closed']+q['closed_heights']); h['proofs'].append('Continuation/B/Close60V4.py')
    s=z['h60p2']; assert s['scope']==[12,60,int(h['owner']),2] and not s['whole_closed'] and s['status']=='OPEN'
    assert sorted(subtract(set(s['secondary_spectrum']),s['closed_heights']))==s['remaining']==[2,4,6,8,16]
    t=z['h60tight']; assert t['scope']==s['scope'] and t['secondary_owner']==s['secondary_owner']
    assert t['status']=='OPEN' and not t['whole_closed'] and t['closed_heights']==[6,16]
    assert sorted(subtract(set(s['remaining']),t['closed_heights']))==t['remaining']==[2,4,8]
    h['owner=2']={'coordinate':'secondary_forced_owner_exponent','owner':str(s['secondary_owner']),
                 'open':t['remaining'],'closed':sorted(s['closed_heights']+t['closed_heights']),
                 'proofs':['Continuation/B/Part60V2.py','Continuation/B/Part60Tight.py']}

    p=h1['v3=0']; q=z['zadvance']; k=z['zfivecover']; f=z['zfive']
    assert q['scope']==k['scope']==f['scope']==[18,1,0] and q['axis']==k['axis']=='v5'
    assert q['parent']==p['open'] and len(q['parent'])==193
    assert len(q['closed'])==11 and sorted(q['closed']+q['tested_open'])==q['selected']
    assert sorted(subtract(set(q['parent']),q['selected']))==q['not_tested']
    m=sorted(subtract(set(q['parent']),q['closed'])); assert m==q['remaining']==k['parent'] and len(m)==f['prior']==182
    cuts=sorted(r['v5'] for r in f['rows'] if r['closed'])
    assert cuts==k['closed'] and len(cuts)==len(f['rows'])==10
    p['open']=sorted(subtract(set(m),cuts)); assert p['open']==k['remaining'] and len(p['open'])==172
    zt=z['z65']; assert zt['scope']==[18,1,0] and zt['axis']=='v5' and zt['parent']==p['open']
    assert len(zt['uniform_closed'])==103 and zt['near_new_closed']==[132,134,136,138]
    assert sorted(zt['uniform_closed']+zt['near_new_closed'])==zt['closed']
    p['open']=sorted(subtract(set(p['open']),zt['closed']))
    assert p['open']==zt['remaining']==list(range(2,132,2))
    zn=z['z30']; assert zn['scope']==[18,1,0] and zn['axis']=='v5' and zn['parent']==p['open']
    assert zn['closed']==list(range(62,132,2))
    p['open']=sorted(subtract(set(p['open']),zn['closed']))
    assert p['open']==zn['remaining']==list(range(2,62,2))
    zn=z['z19']; assert zn['scope']==[18,1,0] and zn['axis']=='v5' and zn['parent']==p['open']
    assert zn['closed']==list(range(40,62,2))
    p['open']=sorted(subtract(set(p['open']),zn['closed']))
    assert p['open']==zn['remaining']==list(range(2,40,2))
    p['proofs']+=['Continuation/E/H1ZeroAdvance.py','Continuation/E/H1ZeroFiveAxisReplay.py',
                  'Continuation/E/H1Zero65.py','Continuation/E/H1Zero30.py','Continuation/E/H1Zero19.py']

    q=z['h66p2']; h=refined['12,66']
    assert (q['f'],q['h'],str(q['owner']),q['primary_height'])==(12,66,h['owner'],2)
    assert h['open']==[2] and not q['whole_primary'] and q['remaining']==[2]
    assert q['secondary_closed']==list(range(4,35,2))
    h['owner=2']={'coordinate':'secondary_forced_owner_exponent','owner':str(q['secondary_owner']),
                 'open':[2],'closed':q['secondary_closed'],'proof':'Continuation/F/H66P2.py'}

    v=z['v36']; p=h1['v3=36']
    assert v['scope']==[18,1,36] and len(v['axis'])==p['prior'] and v['tail']==p['tail']
    cuts=[r['v5'] for r in v['results'] if r['closed']]
    assert cuts==[40,42,46] and len(v['results'])==3
    five=z['v36five']; assert five['scope']==v['scope'] and five['axis']==v['axis'] and five['tail']==v['tail']
    assert [(q['v5'],q['lower_floor'],q['closed']) for q in five['results']]==[(30,2425,True)]
    last=z['v36last']; assert last['scope']==v['scope'] and last['axis']==v['axis'] and last['tail']==v['tail']
    assert [(q['v5'],q['lower_floor'],q['closed']) for q in last['results']]==[(12,2407,True),(16,2405,True)]
    p['open']=sorted(subtract(set(p['open']),cuts+[12,16,30])); assert p['open']==[6]
    p['proofs'].append('Continuation/Lead/H1GenericVectors.py')

    (v,)=z['v30']; assert v['scope']==[18,1,30] and not v['closed'] and v['axis_size']==172
    assert len(set(v['remaining']))==len(v['remaining'])==33 and v['tail']==1354
    b=z['v30more']; assert b['scope']==v['scope'] and b['tail']==v['tail'] and len(b['axis'])==v['axis_size']
    assert set(v['remaining'])<=set(b['axis'])
    new=[q['v5'] for q in b['results'] if q['closed']]
    assert len(new)==len(b['results'])==len(set(new))==15
    live=sorted(subtract(set(v['remaining']),new)); assert len(live)==18
    h1['v3=30']={'coordinate':'v5','prior':v['axis_size'],'tail':v['tail'],'open':live,
                 'proofs':['Continuation/Lead/H1BudgetHeights.py','Continuation/Lead/H1BudgetRefine.py']}
    (v,)=z['v18']; assert 18 in h1['open'] and v['scope']==[18,1,18] and not v['closed']
    assert v['axis_size']==174 and v['tail']==1370 and len(set(v['remaining']))==len(v['remaining'])==67
    h1['v3=18']={'coordinate':'v5','prior':174,'tail':1370,'open':v['remaining'],
                 'proof':'Continuation/Lead/H1BudgetHeights.py'}
    return results,frontier
