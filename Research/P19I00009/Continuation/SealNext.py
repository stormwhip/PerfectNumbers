"""Bind new complete exact scopes after NarrowAgain's replayable complements."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Advance import whole

JOBS={
    'h32':('B/Close32.py',('--last',),'B/Close32LastReceipt.json',True),
    'x30tail1':('A/X30TwoOne.py',('--cold','--check'),'A/X30TwoOneReceipt.json',False),
    'x30tail2':('A/X30TwoZero.py',('--cold','--check'),'A/X30TwoZeroReceipt.json',False),
    'original30':('A/OriginalX30Closure.py',('--check',),'A/OriginalX30ClosureReceipt.json',False),
    'h18':('F/H18Upper.py',('--check',),'F/H18UpperReceipt.json',True),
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
    c=frontier['refined_cells'];p=c['12,32']['alternate_owner'];g=p['owner=4'];r=g['owner=6'];a=z['h32'];s=[12,32]
    assert p['open']==[4] and g['open']==[6] and r['open']==[2]
    assert a['scope']==a['final_scope']==s+[int(p['owner']),4,int(g['owner']),6,int(r['owner']),2]
    assert a['prior_required']=='Part32Q4G6.py --check' and a['closed'] and not a['whole_closed']
    assert a['final_owner']==393255722927713813442452896881 and a['final_exponents']==[1,2,4,5,6,8,9,10] and not a['final_remaining']
    whole(results,frontier,s,'Continuation/B/Close32.py')

    root=[2,6,2,719850697,30];triple=tuple(root[2:]);key=','.join(map(str,triple))
    scopes=c['2,6']['nested']['scopes'];p=scopes[key];g=p['owner=2'];a=z['original30']
    assert p['remaining']==[2] and g['owner']=='32587' and g['open']==[6,30,36]
    live=g['open'];full=[*g['closed']]
    for k,remove in (('x30tail1',[30,36]),('x30tail2',[6])):
        b=z[k];assert b['scope']==root+[54251,2] and b['owner']==32587 and b['key']==[19,30]
        assert b['budget_exponent']==2400 and not b['new_original_exclusions'] and b['initial']==live and b['cut']==remove
        live=sorted(subtract(set(live),remove));full+=remove;assert live==b['remaining']
    assert not live and sorted(full)==list(range(2,89,2))
    assert a['scope']==root and a['original_triple']==list(triple) and a['new_original_exclusions']==[list(triple)]
    assert a['key']==[19,30] and a['budget_exponent']==2400 and a['closed'] and not(a['primary_remaining'] or a['terminal_remaining'])
    assert a['primary_owner']==54251 and len(a['primary_live'])==33 and a['terminal_owner']==32587 and a['terminal_live']==sorted(full)
    frontier['h6_triples_remaining']=sorted(map(list,subtract(set(map(tuple,frontier['h6_triples_remaining'])),[triple])))
    done=set(map(tuple,results['whole_h6_triples_closed']));assert triple not in done
    results['whole_h6_triples_closed']=sorted(map(list,done|{triple}));results.setdefault('whole_h6_triple_proofs',{})[key]='Continuation/A/OriginalX30Closure.py'
    del scopes[key]

    a=z['h18'];p=a['primary'];assert a['scope']==[12,18] and not a['closed'] and 18 in frontier['seconds_remaining']['12']
    assert p['spectrum']==list(range(2,13,2)) and p['first_unaffordable']==27 and a['closed_heights']==[8,10,12]
    assert sorted(subtract(set(p['spectrum']),a['closed_heights']))==a['remaining']==[2,4,6]
    c['12,18']=dict(coordinate='forced_owner_exponent',owner=str(p['owner']),open=a['remaining'],closed=a['closed_heights'],proof='Continuation/F/H18Upper.py')
    return results,frontier
