"""Further exact cuts after the eighteen whole cells in FurtherClosures."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Progress import axis
from Advance import whole

JOBS={
    'part38':('B/Part38.py',('--check',),'B/Part38Receipt.json',True),
    'more38':('B/Part38More.py',('--check',),'B/Part38MoreReceipt.json',True),
    'row38':('B/Part38R45642.py',('--check',),'B/Part38R45642Receipt.json',True),
    'whole38':('B/Close38.py',('--check',),'B/Close38Receipt.json',True),
    'whole36':('B/Close36.py',('--check',),'B/Close36Receipt.json',True),
    'q26':('B/H48Square26.py',('--check',),'B/H48Square26Receipt.json',False),
    'q20':('B/H48Square20.py',('--check',),'B/H48Square20Receipt.json',False),
    'q8':('B/H48Secondary8.py',('--check',),'B/H48Secondary8Receipt.json',False),
    'h42five':('F/H42FiveCheck.py',('--check',),'F/H42FiveReceipt.json',True),
    'h42nine':('F/H42Nine.py',('--check',),'F/H42NineReceipt.json',True),
    'h42twelve':('F/H42Twelve.py',('--check',),'F/H42TwelveReceipt.json',True),
    'v3_18_a':('Lead/H1EighteenCuts.py',('initial','--check'),'Lead/H1EighteenCutsInitialReceipt.json',False),
    'v3_18_b':('Lead/H1EighteenCuts.py',('low','--check'),'Lead/H1EighteenCutsLowReceipt.json',False),
    'h16':('C/H16PostCompose.py',('--check',),'C/H16PostComposeReceipt.json',False),
    'h6r2':('D/H6P2R2Whole.py',(),'D/H6P2R2WholeReceipt.json',False),
    'h6r4810':('D/H6P2Next.py',('4','8','10'),'D/H6P2NextReceipt.json',False),
    'h6merge':('D/H6P2ReceiptMerge.py',(),'D/H6P2ReceiptMergeReceipt.json',False),
    'x4':('A/X4LowFourEight.py',('--cold','--check'),'A/X4LowFourEightReceipt.json',False),
    'x30five':('A/X30LowerFive.py',('--cold','--check'),'A/X30LowerFiveReceipt.json',False),
    'x30two':('A/X30LowerTwo.py',('--cold','--check'),'A/X30LowerTwoReceipt.json',False),
}


def run_bundles(workers):
    def run(t):
        f,args,r,many=t
        z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        if '--cold' in args:
            assert z['cold'];z['cold']=False
        assert z==json.loads((HERE/r).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS.values())))


def path(t):return 'Continuation/'+JOBS[t][0]


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];p=c['12,38'];s=[12,38]
    a,b,d,e=(z[k] for k in ('part38','more38','row38','whole38'))
    assert all(t['scope']==s and t['parent_sha256']==p['parent_sha256'] for t in (a,b,d,e))
    assert e['closed'] and e['whole_closed'] and not e['remaining']
    assert a['history_replayed'] and a['prior_closed']==p['closed']
    left=set(p['open'])
    for t in (a,b,d):
        assert not t['whole_closed'] and t['export_sha256']==e['export_sha256']
        left=subtract(left,t['closed_rows'])
        assert sorted(left)==t['remaining']
    assert left=={45627}
    assert e['prior_required']==[(Path(JOBS[k][0]).name+' --check') for k in ('part38','more38','row38')]
    assert set(e['frozen_rows_exhausted'])==set(p['open'])|set(p['closed']) and len(e['frozen_rows_exhausted'])==22
    assert e['last_row']==45627 and e['last_owner_heights']==list(range(2,17,2))
    whole(results,frontier,s,path('whole38'))
    a=z['whole36'];p=c['12,36'];s=[12,36]
    assert a['scope']==s and a['closed'] and a['whole_closed'] and not a['remaining']
    assert a['owner_heights']==[1,2] and a['primary_owner']==int(p['owner']) and len(a['primary_exhausted_at_owner_square'])==18
    assert set(a['primary_exhausted_at_owner_square'])<=set(p['open'])|set(p['closed'])
    whole(results,frontier,s,path('whole36'))

    p=c['12,48'];g=p['owner=2'];s=[12,48,int(p['owner']),2,int(g['owner'])]
    for h,k in ((26,'q26'),(8,'q8'),(20,'q20')):
        a=z[k];assert a['scope']==s+[h] and a['closed'];axis(g,[h]);g['proofs'].append(path(k))
    assert g['open']==[2,4,16,18,22]

    p=c['12,42'];s=[12,42,int(p['owner'])]
    for h,k,n in ((5,'h42five',20),(9,'h42nine',21),(12,'h42twelve',1)):
        a=z[k];assert a['scope']==s+[h] and a['closed'] and len(a['split']['spectrum'])==n
        axis(p,[h]);p['proofs'].append(path(k))
    assert p['open']==[1,2,6,8,10,16]

    g=c['18,1']['v3=18'];assert len(g['open'])==67
    for k,n,l,k5 in (('v3_18_a',29,1801,125),('v3_18_b',3,2001,4096)):
        a=z[k];assert a['scope']==[18,1,18] and a['tail']==1370 and a['axis_size']==174
        assert len(a['closed'])==n and a['cutoff']==l and a['five_scale']==k5
        assert sorted(t['v5'] for t in a['results'] if t['closed'])==a['closed']
        axis(g,a['closed'])
    assert len(g['open'])==35;g['proofs']=[g.pop('proof'),path('v3_18_a')]

    p=c['18,16'];g=p['owner=2'];a=z['h16']
    assert a['scope']==[18,16,int(p['owner']),2] and a['owner']==int(g['owner']) and not a['closed']
    i=a['parent_remaining'];e=a['new_exact_heights_excluded']
    assert i==g['open'] and len(i)==15 and a['remaining']==[2,4,6]
    assert sorted(subtract(set(i),e))==a['remaining']
    axis(g,e);g['proofs'].append(path('h16'))

    p=c['18,6'];g=p['owner=2'];s=[18,6,int(p['owner']),2];q=int(g['owner'])
    a,b,d=(z[k] for k in ('h6r4810','h6r2','h6merge'))
    assert a['key']==b['key']==d['key']==[19,30] and a['scope']==d['scope']==s and a['owner']==d['owner']==q
    assert b['scope']==s+[q,2] and b['closed'] and not b['remaining'] and not any(t['whole_second_cells_closed'] for t in (a,b,d))
    assert b['initial']==b['excluded']==[2,4,6,8,10,12] and b['strict_naked_tail']==25
    assert a['remaining']==[2,6] and d['remaining']==[6] and d['replayed_children']==[2,4,8,10]
    assert a['initial']==d['initial']==list(range(2,25,2)) and a['strict_naked_tail']==d['strict_naked_tail']==51
    assert sorted(subtract(set(d['initial']),d['excluded']))==d['remaining']==[6]
    axis(g,sorted(set(g['open'])-{6}));g['proofs'].extend(map(path,('h6r2','h6r4810','h6merge')))

    h=c['2,6']['nested']['scopes'];p=h['2,719850697,4'];g=p['sextic_owner'];a=z['x4']
    s=[2,6,2,719850697,4,23280019128724694477380389391,6];assert p['remaining']==[6]
    assert a['scope']==s and a['sextic_owner']==int(g['owner'])==25439 and a['sextic_remaining']==g['open']==[2,4,8]
    assert a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    for k,o,v in ((4,418810164654131521,[2,6]),(8,17902785996181,[6,12])):
        x=a['branches'][str(k)];assert x['scope']==s+[25439,k] and x['owner']==o
        assert sorted(subtract(set(x['initial']),x['cut']))==x['remaining']==v
        g[f'owner={k}']=dict(coordinate='forced_owner_exponent',owner=str(o),open=v,closed=x['cut'],proof=path('x4'))
    p=h['2,719850697,30'];s=[2,6,2,719850697,30]
    for k,v in (('x30five',[2,6,8,10,12]),('x30two',[2,8])):
        a=z[k];assert a['key']==[19,30] and a['scope']==s and a['owner']==54251 and a['budget_exponent']==2400
        assert not a['new_original_exclusions'] and a['initial']==p['remaining']
        assert sorted(subtract(set(p['remaining']),a['cut']))==a['remaining']==v
        p['remaining']=v;p['partitions'].append(path(k))
    return results,frontier
