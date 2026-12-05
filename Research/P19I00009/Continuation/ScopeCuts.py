"""Further cold exact nested restrictions without any whole-cell credit."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract

JOBS={
    'h4desc':('C/H4DescCompose.py',('--check',),'C/H4DescComposeReceipt.json',False),
    'h48quartic':('B/H48SquareQuarticUpper.py',('--check',),'B/H48SquareQuarticUpperReceipt.json',False),
    'h48quartic6':('B/H48SquareQuarticSix.py',('--check',),'B/H48SquareQuarticSixReceipt.json',False),
    'h48quarticmid':('B/H48SquareQuarticMiddle.py',('--check',),'B/H48SquareQuarticMiddleReceipt.json',False),
    'h48quartic2':('B/H48QuarticLast.py',('--check',),'B/H48QuarticLastReceipt.json',False),
    'h34s8':('B/H34SquareEight.py',('--check',),'B/H34SquareEightReceipt.json',False),
    'h34sup':('B/H34SquareUpper.py',('--check',),'B/H34SquareUpperReceipt.json',False),
    'x4lownew':('A/X4Q2LowCut.py',('--cold','--check'),'A/X4Q2LowCutReceipt.json',False),
    'x4uppernew':('A/X4Q2UpperGeometryCut.py',('--cold','--check'),'A/X4Q2UpperGeometryCutReceipt.json',False),
    'h2desc':('C/H2DescCompose.py',('--check',),'C/H2DescComposeReceipt.json',False),
    'd6p10':('D/H6P10Narrow.py',(),'D/H6P10NarrowReceipt.json',True),
    'f10p8':('F/H10EightCompose.py',('--check',),'F/H10EightReceipt.json',True),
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
    c=frontier['refined_cells'];h=c['18,4'];a=z['h4desc'];s=[18,4];q=int(h['owner'])
    assert a['scope']==s and a['primary']==q and not a['closed']
    assert [t['scope'][-1] for t in a['nested']]==[2,4,6,8,10]
    for t,n,m in zip(a['nested'],(26,12,14,11,4),(12,6,5,3,2),strict=True):
        e=t['scope'][-1];assert e in h['open'] and t['scope']==s+[q,e] and not t['closed']
        u=t['exact_heights_excluded'];v=sorted(subtract(set(t['axis']),u));assert v==t['remaining'] and len(v)==m and len(t['axis'])==n
        h[f'owner={e}']=dict(coordinate='forced_owner_exponent',owner=str(t['owner']),open=v,closed=u,tail=t['tail'],proof='Continuation/C/H4DescCompose.py')

    h=c['12,48'];p=h['owner=2'];a=z['h48quartic'];s=[12,48,int(h['owner']),2,int(p['owner']),4]
    assert h['open']==[2] and 4 in p['open'] and a['scope']==s and not a['closed'] and len(a['axis'])==15
    assert sorted(subtract(set(a['axis']),a['cut']))==a['remaining']==[2,4,6,8]
    assert [x['scope'] for x in a['leaves'] if x['closed']]==[s+[a['owner'],e] for e in a['cut']]
    b=z['h48quartic6'];assert b['scope']==s+[a['owner'],6] and b['closed'] and b['carriers']==[[True,0,{'crt':4962,'shape':2343}]]
    m=z['h48quarticmid'];assert m['scope']==s+[a['owner']] and m['cut']==[4,8] and not m['closed']
    assert [x['scope'] for x in m['leaves'] if x['closed']]==[m['scope']+[e] for e in m['cut']]
    v=z['h48quartic2'];assert v['scope']==s+[a['owner'],2] and v['closed'] and len(v['axis'])==11 and len(v['fifth_axis'])==9
    direct=[v['scope']+[v['owner'],e] for e in v['axis'] if e!=2]
    deep=[v['scope']+[v['owner'],2,v['fifth'],e] for e in v['fifth_axis']]
    assert [x['scope'] for x in v['leaves'] if x['closed']]==direct+deep
    assert not subtract(set(a['remaining']),[2,4,6,8])
    p['open']=sorted(subtract(set(p['open']),[4]));assert p['open']==[2,16]
    p['closed']=sorted([*p['closed'],4]);p['proofs'].extend(['Continuation/B/H48SquareQuarticUpper.py','Continuation/B/H48SquareQuarticSix.py','Continuation/B/H48SquareQuarticMiddle.py','Continuation/B/H48QuarticLast.py'])

    a=z['h34s8'];h=c['12,34'];p=h['owner=2'];b=p['owner=2'];s=[12,34,int(h['owner']),2,int(p['owner']),2,int(b['owner']),8]
    assert a['scope']==s and a['closed'] and not a['remaining'] and [x['scope'] for x in a['leaves'] if x['closed']]==[s+[a['owner'],e] for e in a['axis']]
    u=z['h34sup'];assert u['scope']==s[:-2] and u['owner']==int(b['owner']) and u['axis']==sorted(b['open']+b['closed'])
    cut=u['cut'];assert not u['closed'] and cut==list(range(10,39,2)) and sorted(subtract(set(u['axis']),cut))==u['remaining']==[2,4,6,8]
    assert [x['scope'] for x in u['leaves'] if x['closed']]==[s[:-2]+[u['owner'],e] for e in cut]
    b['open']=sorted(subtract(set(b['open']),[8,*cut]));b['closed']=sorted([*b['closed'],8,*cut]);b['proofs']=[b.pop('proof'),'Continuation/B/H34SquareEight.py','Continuation/B/H34SquareUpper.py']

    h=c['2,6']['nested']['scopes']['2,719850697,4']['sextic_owner'];p=h['owner=2'];s=[2,6,2,719850697,4,23280019128724694477380389391,6,25439,2]
    for k,q,e,f in (('x4lownew',418699,[10],'X4Q2LowCut.py'),('x4uppernew',331711,[40,42],'X4Q2UpperGeometryCut.py')):
        a=z[k];b=p['axes'][str(q)];assert a['scope']==s and a['owner']==q and a['initial']==b['open'] and a['cut']==e
        assert a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
        b['open']=sorted(subtract(set(b['open']),e));b['closed']=sorted([*b['closed'],*e]);assert b['open']==a['remaining']
        p['proofs'].append('Continuation/A/'+f)
    a=z['h2desc'];h=c['18,2'];s=[18,2];q=int(h['owner'])
    assert a['scope']==s and a['owner']==q and a['tail']==183 and not a['closed'] and a['remaining']==h['open']
    assert sorted(subtract(set(a['axis']),a['exact_heights_excluded']))==h['open'] and len(a['exact_heights_excluded'])==27
    assert set(a['exact_heights_excluded'])<=set(h['closed']) and 84 in a['exact_heights_excluded']
    h['proofs'].append('Continuation/C/H2DescCompose.py')
    assert [t['scope'][-1] for t in a['nested']]==[4,6,16,18]
    for t,n,m in zip(a['nested'],(25,8,10,2),(8,5,4,1),strict=True):
        e=t['scope'][-1];assert e in h['open'] and t['scope']==s+[q,e] and not t['closed']
        u=t['exact_heights_excluded'];v=sorted(subtract(set(t['axis']),u));assert v==t['remaining'] and len(v)==m and len(t['axis'])==n
        h[f'owner={e}']=dict(coordinate='forced_owner_exponent',owner=str(t['owner']),open=v,closed=u,tail=t['tail'],proof='Continuation/C/H2DescCompose.py')

    a=z['d6p10'];h=c['18,6'];s=[18,6,int(h['owner']),10];b=a['downstream_q2'];x=int(a['owner']);y=int(b['owner'])
    assert h['open']==[10] and a['scope']==s and not a['closed'] and a['whole_second_cells_closed']==[]
    assert sorted(subtract(set(a['initial']),a['excluded']))==a['remaining']==[2] and a['strict_naked_tail']==48
    assert b['scope']==s+[x,2] and not b['closed'] and len(b['initial'])==20 and b['strict_naked_tail']==56
    assert sorted(subtract(set(b['initial']),b['excluded']))==b['remaining']==[2]
    h['owner=10']=dict(coordinate='forced_owner_exponent',owner=str(x),open=[2],closed=a['excluded'],tail=48,proof='Continuation/D/H6P10Narrow.py',**{'owner=2':dict(coordinate='forced_owner_exponent',owner=str(y),open=[2],closed=b['excluded'],tail=56,proof='Continuation/D/H6P10Narrow.py')})

    a=z['f10p8'];h=c['12,10'];p=h['axes']['primary'];s=[12,10,int(p['owner']),8];b=a['secondary']
    assert a['scope']==s and a['closed'] and not a['remaining'] and a['leaves']==34
    assert len(b['spectrum'])==13 and b['first_unaffordable']==35 and len(a['tertiary_q2']['spectrum'])==11
    p['open']=sorted(subtract(set(p['open']),[8]));assert p['open']==[1,2,6,10]
    p['closed']=sorted([*p['closed'],8]);h['proofs'].append('Continuation/F/H10EightCompose.py')
    return results,frontier
