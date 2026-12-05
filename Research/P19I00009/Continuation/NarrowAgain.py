"""Scoped arithmetic after FinalNarrow; never changes a whole-cell count by a scoped cut."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Progress import axis

JOBS={
    'h34upper':('B/H34Upper.py',('--check',),'B/H34UpperReceipt.json',False),
    'h34square':('B/H34Square.py',('--check',),'B/H34SquareReceipt.json',False),
    'h26':('F/H26Cover.py',('--check',),'F/H26CoverReceipt.json',True),
    'h26sixteen':('F/H26Sixteen.py',('--check',),'F/H26SixteenReceipt.json',True),
    'h26twenty':('F/H26Twenty.py',('--check',),'F/H26TwentyReceipt.json',False),
    'h28':('F/H28Upper.py',('--check',),'F/H28UpperReceipt.json',True),
    'h28one':('F/H28OneCheck.py',('--check',),'F/H28OneReceipt.json',True),
    'h22':('F/H22Upper.py',('--check',),'F/H22UpperReceipt.json',True),
    'q18':('B/H48Square18.py',('--check',),'B/H48Square18Receipt.json',False),
    'q22':('B/H48Square22.py',('--check',),'B/H48Square22Receipt.json',False),
    'h32upper':('B/Part32Upper.py',('--check',),'B/Part32UpperReceipt.json',True),
    'h32v':('B/Part32V.py',('--check',),'B/Part32VReceipt.json',True),
    'h32w1':('B/Part32W1.py',('--check',),'B/Part32W1Receipt.json',True),
    'h32w2':('B/Close32W2.py',('--check',),'B/Close32W2Receipt.json',True),
    'h32v2':('B/Close32V2.py',('--check',),'B/Close32V2Receipt.json',True),
    'h32q2':('B/Close32Q2.py',('--check',),'B/Close32Q2Receipt.json',True),
    'h32side':('B/Part32Sides.py',('--check',),'B/Part32SidesReceipt.json',True),
    'h32h10':('B/Part32H10.py',('--check',),'B/Part32H10Receipt.json',True),
    'h32q66':('B/Cut32Q6H6.py',('--check',),'B/Cut32Q6H6Receipt.json',True),
    'h32q48':('B/Cut32Q4G8.py',('--check',),'B/Cut32Q4G8Receipt.json',True),
    'h32q6':('B/Close32Q6.py',('--check',),'B/Close32Q6Receipt.json',True),
    'h32q4h6':('B/Cut32Q4H6.py',('--check',),'B/Cut32Q4H6Receipt.json',True),
    'h32final':('B/Part32Q4G6.py',('--check',),'B/Part32Q4G6Receipt.json',True),
    'h42one':('F/H42OneHigh.py',('--check',),'F/H42OneHighReceipt.json',True),
    'h42one4':('F/H42OneBind.py',('q4',),'F/H42OneQ4Receipt.json',True),
    'h42one8':('F/H42OneBind.py',('q8',),'F/H42OneQ8Receipt.json',True),
    'x30one':('A/X30LowerOne.py',('--cold','--check'),'A/X30LowerOneReceipt.json',False),
    'x30nine':('A/X30TwoNine.py',('--cold','--check'),'A/X30TwoNineReceipt.json',False),
    'x4fouronly':('A/X4LowFourOnly.py',('--cold','--check'),'A/X4LowFourOnlyReceipt.json',False),
    'x4fourtwo':('A/X4LowFourTwo.py',('--cold','--check'),'A/X4LowFourTwoReceipt.json',False),
    'x30eight':('A/X30TwoEight.py',('--cold','--check'),'A/X30TwoEightReceipt.json',False),
    'x30seven':('A/X30TwoSeven.py',('--cold','--check'),'A/X30TwoSevenReceipt.json',False),
    'x30five2':('A/X30TwoFive.py',('--cold','--check'),'A/X30TwoFiveReceipt.json',False),
    'x30three':('A/X30TwoThree.py',('--cold','--check'),'A/X30TwoThreeReceipt.json',False),
    'h16':('C/H16PostLowCompose.py',('--check',),'C/H16PostLowComposeReceipt.json',False),
    'h16r2':('C/H16Child2Compose.py',('--check',),'C/H16Child2ComposeReceipt.json',False),
    'h16r2q2':('C/H16Child2Fourth.py',('2','--high'),'C/H16Child2Fourth2HighReceipt.json',False),
    'h1v3_16':('Lead/H1SixteenCuts.py',('--check',),'Lead/H1SixteenCutsReceipt.json',False),
    'h6wholep2':('D/H6P2WholeR18.py',(),'D/H6P2WholeR18Receipt.json',False),
    'h6p1':('D/H6P1Narrow.py',(),'D/H6P1NarrowReceipt.json',False),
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


def path(k):return 'Continuation/'+JOBS[k][0]


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];a=z['h34upper'];s=[12,34]
    assert a['scope']==s and 34 in frontier['seconds_remaining']['12'] and '12,34' not in c
    q=a['owner'];assert q%4==3 and a['initial']==[2,4,6] and not a['whole_closed']
    assert [(t['scope'],t['closed']) for t in a['states']]==[(s+[q,h],True) for h in a['closed_heights']]
    assert sorted(subtract(set(a['initial']),a['closed_heights']))==a['remaining']==[2]
    p=c['12,34']=dict(coordinate='forced_owner_exponent',owner=str(q),open=a['remaining'],closed=a['closed_heights'],proof=path('h34upper'))
    a=z['h34square'];i=a['initial'];e=a['excluded'];r=a['owner']
    assert a['scope']==[12,34,q,2] and r==854308671269 and not a['closed'] and len(i)==26 and len(e)==24
    assert sorted(subtract(set(i),e))==a['remaining']==[2,4]
    assert all(a['results'][str(k)]['scope']==a['scope']+[r,k] and a['results'][str(k)]['closed'] for k in e)
    p['owner=2']=dict(coordinate='forced_owner_exponent',owner=str(r),open=a['remaining'],closed=e,proof=path('h34square'))

    p=c['12,32'];a,b,d,e,f,g=(z[k] for k in ('h32upper','h32v','h32w1','h32w2','h32v2','h32q2'))
    s=[12,32];q=a['owner'];v=b['owner'];w=e['owner']
    assert a['scope']==s and len(a['spectrum'])==14 and sorted(subtract(set(a['spectrum']),a['closed_heights']))==a['remaining']==[2,4,6]
    assert b['scope']==s+[q,2] and b['prior_required']=='Part32Upper.py --check' and sorted(subtract(set(b['spectrum']),b['closed_heights']))==b['remaining']==[2,6]
    assert d['scope']==e['scope']+[w,1] and d['closed'] and e['scope']==f['scope']==s+[q,2,v,2]
    assert d['prior_required']==e['prior_required']=='Part32V.py --check' and e['closed_heights']==[2,4] and f['closed']
    assert set(f['exhausted'])==set(e['spectrum']) and e['owner']==f['owner'] and f['tertiary_remaining']==[6]
    assert f['prior_required']==['Part32V.py --check','Part32W1.py --check','Close32W2.py --check']
    assert g['scope']==b['scope'] and g['closed'] and g['last_tertiary']==[v,6] and not g['tertiary_remaining'] and g['remaining']==[4,6]
    assert g['prior_required']==['Part32Upper.py --check','Part32V.py --check','Close32V2.py --check']
    assert not any(z0['whole_closed'] for z0 in (a,b,d,e,f,g))
    p['alternate_owner']=p32=dict(coordinate='forced_owner_exponent',owner=str(q),open=g['remaining'],closed=sorted(subtract(set(a['spectrum']),g['remaining'])),
                              proofs=[path(k) for k in ('h32upper','h32v','h32w1','h32w2','h32v2','h32q2')])
    a,b=z['h32side'],z['h32h10'];assert a['scope']==b['scope']==s and a['owner']==b['owner']==q
    assert a['remaining']==[2,4,6] and b['remaining']==[4,6] and not(a['whole_closed'] or b['whole_closed'])
    assert a['prior_required']=='Part32Upper.py --check' and b['prior_required']==['Close32Q2.py --check','Part32Sides.py --check']
    y=a['alternate_owner'];w=a['alternate_square_owner'];assert y==b['alternate_owner'] and w==b['alternate_square_owner']
    for h,l in (('4',[2,6,8]),('6',[2,6])):
        t=a['subaxes'][h];assert sorted(subtract(set(t['alternate_spectrum']),t['alternate_closed']))==t['alternate_remaining']==l
        m=subtract(set(t['alternate_square_spectrum']),t['alternate_square_closed']);assert sorted(m)==t['alternate_square_remaining']
        closed=b['alternate_square_closed'][h];assert sorted(subtract(m,closed))==b['alternate_square_remaining'][h]==[6]
        p32[f'owner={h}']=dict(coordinate='forced_owner_exponent',owner=str(y),open=l,closed=t['alternate_closed'],proof=path('h32side'),
                               **{'owner=2':dict(coordinate='forced_owner_exponent',owner=str(w),open=[6],closed=sorted(t['alternate_square_closed']+closed),proofs=[path('h32side'),path('h32h10')])})
    a=z['h32q66'];g=p32['owner=6']
    assert a['scope']==s+[q,6,y,2,w,6] and a['owner']==q and a['alternate_owner']==y and a['closed'] and not a['whole_closed']
    assert a['prior_required']=='Part32H10.py --check' and a['alternate_remaining']=={'4':[2,6,8],'6':[6]} and a['remaining']==p32['open']
    assert g['owner=2']['open']==[6];del g['owner=2'];axis(g,[2]);g['proofs']=[g.pop('proof'),path('h32q66')]
    a=z['h32q48'];g=p32['owner=4'];assert a['scope']==s+[q,4,y,8] and a['closed'] and not a['whole_closed']
    assert a['owner']==q and a['alternate_owner']==y and a['prior_required']=='Cut32Q6H6.py --check' and a['remaining']==p32['open']
    axis(g,[8]);g['proofs']=[g.pop('proof'),path('h32q48')]
    assert a['alternate_remaining']=={j:p32[f'owner={j}']['open'] for j in ('4','6')}=={'4':[2,6],'6':[6]}
    b=z['h32q6'];assert b['scope']==s+[q,6] and b['closed'] and not b['whole_closed']
    assert b['prior_required']=='Cut32Q4G8.py --check' and b['alternate_owner']==y and b['last_alternate']==[y,6]
    assert b['alternate_remaining']=={'4':[2,6]} and b['remaining']==[4];axis(p32,[6]);del p32['owner=6'];p32['proofs'].append(path('h32q6'))
    a=z['h32q4h6'];g=p32['owner=4'];assert a['scope']==s+[q,4,y,2,w,6] and a['closed'] and not a['whole_closed']
    assert a['alternate_owner']==y and a['primary_owner']==854308671269 and len(a['primary_closed'])==19
    assert a['prior_required']=='Close32Q6.py --check' and a['remaining']==p32['open']==[4]
    assert g['owner=2']['open']==[6];del g['owner=2'];axis(g,[2]);g['proofs'].append(path('h32q4h6'))
    assert g['open']==a['alternate_remaining']==[6]
    a=z['h32final'];assert a['scope']==s+[q,4,y,6] and a['prior_required']=='Cut32Q4H6.py --check' and not a['whole_closed']
    assert a['remaining']==p32['open']==[4] and a['alternate_owner']==y and a['alternate_remaining']==g['open']
    assert a['primary_owner']==854308671269 and len(a['primary_spectrum'])==22 and a['primary_remaining']==[2]
    g['owner=6']=dict(coordinate='forced_owner_exponent',owner=str(a['primary_owner']),open=[2],closed=sorted(subtract(set(a['primary_spectrum']),[2])),proof=path('h32final'))

    a=z['h26'];sp=a['split'];i=sp['spectrum'];e=sorted([*a['abundance_closed'],*(int(j) for j in a['bank']),*a['nested_closed']])
    assert a['scope']==[12,26] and not a['closed'] and sp['owner']==854308671269 and sp['first_unaffordable']==100
    assert len(i)==37 and len(e)==31 and sorted(subtract(set(i),e))==a['remaining']==[2,6,8,16,18,20]
    p=c['12,26']=dict(coordinate='forced_owner_exponent',owner=str(sp['owner']),open=a['remaining'],closed=e,proofs=[path('h26')])
    a=z['h26sixteen'];assert a['scope']==[12,26,int(p['owner']),16] and a['closed'] and not a['remaining']
    assert a['split']['spectrum']==a['covered']==[2] and a['split']['first_unaffordable']==7
    axis(p,[16]);p['proofs'].append(path('h26sixteen'));assert p['open']==[2,6,8,18,20]
    a=z['h26twenty'];assert a['scope']==[12,26,int(p['owner']),20] and a['closed'] and a['strict_named_nonlinear']
    assert not any(a[k] for k in ('interior','named','free')) and len(a['carriers'])==1
    cover,=a['carriers'];assert cover['complete'] and not cover['open'] and cover['stats']['crt']==672
    axis(p,[20]);p['proofs'].append(path('h26twenty'));assert p['open']==[2,6,8,18]
    a=z['h28'];sp=a['split'];assert a['scope']==[12,28] and not a['closed'] and sp['spectrum']==[1,2,4,5,6]
    assert sp['first_unaffordable']==13 and a['closed_heights']==[4,5,6] and len(a['empty_mandatory_at6'])==6
    assert sorted(subtract(set(sp['spectrum']),a['closed_heights']))==a['remaining']==[1,2]
    p=c['12,28']=dict(coordinate='forced_owner_exponent',owner=str(sp['owner']),open=a['remaining'],closed=a['closed_heights'],proof=path('h28'))
    a=z['h28one'];assert a['scope']==[12,28,int(p['owner']),1] and not a['closed'];sp=a['split']
    e=sorted([*a['abundance_closed'],*(int(j) for j in a['bank'])]);assert len(e)==11
    assert sp['spectrum']==list(range(2,27,2)) and sp['first_unaffordable']==53 and sorted(subtract(set(sp['spectrum']),e))==a['remaining']==[2,6]
    p['owner=1']=dict(coordinate='forced_owner_exponent',owner=str(sp['owner']),open=a['remaining'],closed=e,proof=path('h28one'))
    a=z['h22'];sp=a['split'];assert a['scope']==[12,22] and not a['closed'] and sp['spectrum']==[2,4,6,8,10]
    assert sp['first_unaffordable']==23 and a['closed_heights']==[6,8,10] and a['bank']=={'6':2732,'8':3062,'10':3409}
    assert sorted(subtract(set(sp['spectrum']),a['closed_heights']))==a['remaining']==[2,4]
    c['12,22']=dict(coordinate='forced_owner_exponent',owner=str(sp['owner']),open=a['remaining'],closed=a['closed_heights'],proof=path('h22'))

    p=c['12,48'];g=p['owner=2'];q=int(g['owner'])
    for h,k,i in ((18,'q18',[1,2,4,5,6,8,9]),(22,'q22',list(range(2,27,2)))):
        a=z[k];assert a['scope']==[12,48,int(p['owner']),2,q,h] and a['closed'] and a['axis']==i
        assert [(t['scope'],t['closed']) for t in a['cases']]==[(a['scope']+[a['owner'],e],True) for e in i]
        axis(g,[h]);g['proofs'].append(path(k))
    assert g['open']==[2,4,16]

    p=c['12,42'];s=[12,42,int(p['owner']),1];q=3922790083;a=z['h42one']
    assert 1 in p['open'] and a['scope']==s and not a['closed'] and a['split']['owner']==q
    i=a['split']['spectrum'];assert i==list(range(2,53,2)) and a['remaining']==[2,4,6,8,10,12]
    k=set(i)-set(a['remaining']);assert {int(e) for d in (a['cheap_closed'],a['bank']) for e in d}==k
    for e,m,ax in [(4,'h42one4',[2,4,6,8,10,12,14]),(8,'h42one8',[2,4,6,8])]:
        b=z[m];assert b['scope']==s+[q,e] and b['closed'] and not b['remaining'] and b['split']['spectrum']==ax;k.add(e)
    v=sorted(subtract(set(i),sorted(k)));assert v==[2,6,10,12]
    p['owner=1']=dict(coordinate='forced_owner_exponent',owner=str(q),open=v,closed=sorted(k),proofs=[path(k) for k in ('h42one','h42one4','h42one8')])

    p=c['2,6']['nested']['scopes']['2,719850697,30'];a=z['x30one']
    assert a['key']==[19,30] and a['scope']==[2,6,2,719850697,30] and a['owner']==54251
    assert not a['new_original_exclusions'] and a['budget_exponent']==2400 and a['initial']==p['remaining']==[2,8]
    assert sorted(subtract(set(a['initial']),a['cut']))==a['remaining']==[2]
    p['remaining']=a['remaining'];p['partitions'].append(path('x30one'))
    b=z['x30nine'];assert b['scope']==a['scope']+[a['owner'],2] and b['owner']==32587 and b['key']==[19,30]
    assert not b['new_original_exclusions'] and b['budget_exponent']==2400 and b['live']==list(range(2,89,2))
    assert len(b['cut'])==35 and sorted(subtract(set(b['live']),b['cut']))==b['remaining']==[6,12,16,18,22,24,28,30,36]
    p['owner=2']=g=dict(coordinate='forced_owner_exponent',owner=str(b['owner']),open=b['remaining'],closed=b['cut'],proofs=[path('x30nine')])
    for h,k in ((12,'x30eight'),(16,'x30seven')):
        d=z[k];assert (d['scope'],d['owner'],d['key'],d['budget_exponent'])==(b['scope'],b['owner'],[19,30],2400)
        assert not d['new_original_exclusions'] and d['initial']==g['open'] and d['cut']==[h]
        axis(g,[h]);g['proofs'].append(path(k));assert g['open']==d['remaining']
    assert g['open']==[6,18,22,24,28,30,36]
    d=z['x30five2'];assert (d['scope'],d['owner'],d['key'],d['budget_exponent'])==(b['scope'],b['owner'],[19,30],2400)
    assert not d['new_original_exclusions'] and d['initial']==g['open'] and d['cut']==[24,28]
    axis(g,d['cut']);g['proofs'].append(path('x30five2'));assert g['open']==d['remaining']==[6,18,22,30,36]
    d=z['x30three'];assert (d['scope'],d['owner'],d['key'],d['budget_exponent'])==(b['scope'],b['owner'],[19,30],2400)
    assert not d['new_original_exclusions'] and d['initial']==g['open'] and d['cut']==[18,22]
    axis(g,d['cut']);g['proofs'].append(path('x30three'));assert g['open']==d['remaining']==[6,30,36]

    p=c['2,6']['nested']['scopes']['2,719850697,4']['sextic_owner'];g=p['owner=4'];a=z['x4fouronly']
    assert a['scope']==[2,6,2,719850697,4,23280019128724694477380389391,6,25439,4]
    assert a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    assert a['sextic_owner']==int(p['owner']) and a['sextic_remaining']==p['open'] and a['owner']==int(g['owner'])
    assert a['initial']==g['open']==[2,6] and sorted(subtract(set(a['initial']),a['cut']))==a['remaining']==[2]
    axis(g,a['cut']);g['proofs']=[g.pop('proof'),path('x4fouronly')]
    b=z['x4fourtwo'];assert b['scope']==a['scope']+[a['owner'],2] and b['owner']==44605247386985317
    assert b['key']==[19,30] and b['budget_exponent']==2400 and not b['new_original_exclusions']
    assert len(b['live'])==12 and sorted(subtract(set(b['live']),b['cut']))==b['remaining']==[6,10]
    g['owner=2']=dict(coordinate='forced_owner_exponent',owner=str(b['owner']),open=b['remaining'],closed=b['cut'],proof=path('x4fourtwo'))

    p=c['18,16'];g=p['owner=2'];a=z['h16']
    assert a['scope']==[18,16,int(p['owner']),2] and a['owner']==int(g['owner']) and not a['closed']
    i=a['parent_remaining'];e=a['new_exact_heights_excluded']
    assert i==g['open']==[2,4,6] and e==[4,6] and sorted(subtract(set(i),e))==a['remaining']==[2]
    axis(g,e);g['proofs'].append(path('h16'))
    b=z['h16r2'];assert b['scope']==a['scope']+[int(g['owner']),2] and not b['closed']
    assert b['owner']==38011 and len(b['exact_heights_excluded'])==36 and b['remaining']==[2]
    g['owner=2']=u=dict(coordinate='forced_owner_exponent',owner='38011',open=b['remaining'],closed=b['exact_heights_excluded'],proof=path('h16r2'))
    d=z['h16r2q2'];i=d['axis'];assert d['scope']==b['scope']+[int(u['owner']),2] and int(d['owner'])==1321 and d['tail']==219 and len(i)==82
    t=sorted(set(i)-set(d['remaining']));assert len(t)==68 and d['remaining']==[2,6,8,10,12,16,18,20,22,26,36,40,42,48]
    u['owner=2']=dict(coordinate='forced_owner_exponent',owner='1321',open=d['remaining'],closed=t,proof=path('h16r2q2'))

    p=c['18,1']['v3=16'];a=z['h1v3_16'];assert a['scope']==[18,1,16] and a['tail']==1372
    assert a['axis_size']==174 and a['cutoff']==1409 and a['five_scale']==125 and a['closed']==[256,262,270,276]
    assert sorted(v['v5'] for v in a['results'] if v['closed'])==a['closed']
    axis(p,a['closed']);p['proofs']=[p.pop('proof'),path('h1v3_16')]

    p=c['18,6'];a=z['h6wholep2'];q=int(p['owner']);assert a['key']==[19,30] and a['scope']==[18,6] and a['owner']==q
    assert a['strict_naked_tail']==78 and not a['closed'] and not a['whole_second_cells_closed'] and len(a['initial'])==29
    assert sorted(subtract(set(a['initial']),a['prior_excluded']))==p['open']
    cut=a['additional_excluded'];assert cut==[2,5,13,14,16,17,18,20]
    assert sorted(subtract(set(a['initial']),a['excluded']))==a['remaining']==[1,4,8,10,12]
    g=p['owner=2'];b=a['exact_P2'];assert b['scope']==[18,6,q,2] and b['owner']==int(g['owner']) and b['closed']
    assert g['open']==[6] and not b['remaining'] and b['excluded']==b['initial']==list(range(2,25,2))
    assert b['replayed_children']==[2,4,6,8,10] and not b['whole_second_cells_closed'];del p['owner=2']
    axis(p,cut);p['proofs']=[p.pop('proof'),path('h6wholep2')];assert p['open']==a['remaining']
    a=z['h6p1'];assert a['scope']==[18,6,q,1] and not a['closed'] and not a['whole_second_cells_closed']
    i=a['initial'];e=a['excluded'];assert a['owner']==8019079 and a['strict_naked_tail']==135 and i==list(range(2,67,2))
    assert sorted(subtract(set(i),e))==a['remaining']==[2]
    p['owner=1']=dict(coordinate='forced_owner_exponent',owner='8019079',open=a['remaining'],closed=e,proof=path('h6p1'))
    return results,frontier
