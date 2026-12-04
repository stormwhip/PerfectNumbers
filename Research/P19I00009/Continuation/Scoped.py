"""Supplementary exact partitions that do not close a second cell or original triple."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract


def run_bundles(workers):
    jobs={
        'b':('B/Probe32x36.py',('--accepted',),True),
        'f':('F/H66Next.py',(),True),
        'a':('A/Partial.py',('--cold',),False),
        'v36':('Lead/H1BudgetHeights.py',(36,'--check'),False),
        'v36_22':('Lead/H1Budget36.py',(22,'--check'),False),
    }
    def run(job):
        f,args,many=job
        raw=command(HERE/f,*args,lines=many)
        return raw[-1] if many else raw
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(run,jobs.values())))


def apply(results,frontier,z):
    assert results['status']==frontier['status']=='OPEN' and results['key']==frontier['key']==[19,30]
    seconds=frontier['seconds_remaining']; refined=frontier['refined_cells']
    assert all(h in seconds['12'] for h in (32,36,66)) and seconds['2']==[6]
    s=z['b']; assert s['status']=='OPEN' and set(s['cells'])=={'32','36'}
    for h,n,left in ((32,35,29),(36,34,28)):
        cell=s['cells'][str(h)]
        assert cell['scope']==[12,h] and cell['owner']==854308671269 and not cell['whole_closed']
        a,b=cell['closed_heights'],cell['remaining']
        assert len(a)==6 and len(set(b))==len(b)==left and len(set(a+b))==n
        refined[f'12,{h}']={'coordinate':'forced_owner_exponent','owner':str(cell['owner']),
                            'open':b,'closed':a,'proof':'Continuation/B/Probe32x36.py'}
    f=z['f']; old=refined['12,66']; assert (f['f'],f['h'],str(f['owner']))==(12,66,old['owner']) and not f['whole_cell']
    a=f['closed_heights']; assert a==[17,18,20,21,22,24]
    old['open']=sorted(subtract(set(old['open']),a)); assert len(old['open'])==11
    old['closed']=sorted(old['closed']+a)
    old['proofs']=[old.pop('proof'),'Continuation/F/H66Next.py']

    ca=z['a']; assert ca['scope']==[2,6] and ca['status']=='OPEN' and ca['cold'] and not ca['new_original_exclusions']
    want={(2,719850697,4):4,(2,719850697,8):3,(2,719850697,30):12,(22,47,2):43}
    remain=set(map(tuple,frontier['h6_triples_remaining']))
    assert set(want)<=remain and [tuple(r['original']) for r in ca['partial']]==list(want)
    out={}
    for row in ca['partial']:
        key=tuple(row['original']); parts=row['partitions']; gone=row.get('closed_descendants',[])
        assert len(row['remaining'])==want[key]
        assert parts[0]['scope']==[2,6,*key]
        assert all(p['scope'][:5]==[2,6,*key] and set(p['open'])<=set(p['live']) for p in parts)
        assert all(c[:5]==[2,6,*key] for c in gone)
        direct=[c[-1] for c in gone if len(c)==7 and c[:-1]==[2,6,*key,parts[0]['owner']]]
        reduction=subtract(set(parts[0]['open']),direct)
        assert sorted(reduction)==sorted(row['remaining']) and len(reduction)==len(row['remaining'])
        row['remaining']=sorted(reduction)
        item={k:v for k,v in row.items() if k!='original'}
        if key==(2,719850697,8):
            assert parts[1]['scope']==[2,6,*key,parts[0]['owner'],1]
            assert sorted(subtract(set(parts[1]['open']),[c[-1] for c in gone]))==row['refined_owner_remaining']
            (q,)=row['local_exact']
            assert q['scope']==[2,6,*key,parts[0]['owner'],4] and 4 in row['remaining']
            assert (q['owner'],q['height'])==(3,4) and len(set(q['bans']))==53
            assert {r['euler'] for r in q['placement_domains']}=={None,37,15901}
            q['proof']='Continuation/A/X8Abundance.py'
        out[','.join(map(str,key))]=item
    inherited=refined['2,6']
    assert 'anchor22_interior' in inherited and 'nested' not in inherited
    inherited['nested']={'coordinate':'original_triple','proof':'Continuation/A/Partial.py','scopes':out}

    (v,)=z['v36']; h1=refined['18,1']
    assert 36 in h1['open'] and v['scope']==[18,1,36] and not v['closed']
    assert v['axis_size']==172 and v['tail']==1350 and len(v['remaining'])==len(set(v['remaining']))==19
    t=z['v36_22']; assert t['scope']==v['scope'] and t['tail']==v['tail'] and len(t['axis'])==v['axis_size']
    assert set(v['remaining'])<=set(t['axis'])
    assert [(q['v5'],q['closed'],q['lower_floor']) for q in t['results']]==[(22,True,2402)]
    assert sorted(subtract(set(t['axis']),[22]))==t['open']
    h1['v3=36']={'coordinate':'v5','prior':v['axis_size'],'tail':v['tail'],
                 'open':sorted(subtract(set(v['remaining']),[22])),
                 'proofs':['Continuation/Lead/H1BudgetHeights.py','Continuation/Lead/H1Budget36.py']}
    return results,frontier
