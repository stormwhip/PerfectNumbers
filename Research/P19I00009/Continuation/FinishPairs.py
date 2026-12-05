"""Finish separate h34 and h48 cells by matching their last exact owner axes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command
from Advance import whole

JOBS={'h34s2':('B/H34SquareTwo.py',('--check','--workers',2),False),
      'h48q2':('D/H48Q2Whole.py',('--check','--workers',3),True),
      'h48q16':('B/H48Q16.py',('--check',),False)}


def run_bundles(workers):
    def one(j):
        f,args,many=j;z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        assert z==json.loads((HERE/(f.removesuffix('.py')+'Receipt.json')).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=min(workers,3)) as e:
        return dict(zip(JOBS,e.map(one,JOBS.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    cells=frontier['refined_cells']
    h=cells['12,34'];p=h['owner=2'];q=p['owner=2'];a=z['h34s2']
    s=[12,34,int(h['owner']),2,int(p['owner']),2,int(q['owner']),2]
    assert a['scope']==s and a['closed'] and not a['remaining'] and len(a['axis'])==23
    assert h['open']==p['open']==q['open']==[2] and h['closed']==[4,6]
    assert sorted(p['closed']+p['open'])==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34]
    assert sorted(q['closed']+q['open'])==list(range(2,40,2)) and q['proofs'][-1]=='Continuation/B/H34SquareFour.py'
    assert a['fourth_axes']==[[2,4,6,8,10,12,14,16],[1,2,4,5,6]] and a['fifth_axis']==[2,4,6,8]
    v=a['owner'];w=5139030800958085467391;j=18582299755204921664728544255772871;u=17927599992695293012731085413530644227188758717
    assert [x['scope'] for x in a['leaves'] if x['closed']]==([s+[v,k] for k in a['axis'] if k not in (4,6)]
        +[s+[v,4,w,k] for k in a['fourth_axes'][0] if k!=2]+[s+[v,4,w,2,j,k] for k in a['fifth_axis']]
        +[s+[v,6,u,k] for k in a['fourth_axes'][1]])
    whole(results,frontier,[12,34],'Continuation/FinishPairs.py')

    h=cells['12,48'];q=h['owner=2'];a,b=z['h48q2'],z['h48q16'];s=[12,48,int(h['owner']),2,int(q['owner'])]
    assert h['open']==[2] and len(h['closed'])==29 and h['tail']==82
    assert q['open']==[2,16] and sorted(q['closed']+q['open'])==list(range(2,44,2))
    assert a['scope']==s+[2] and b['scope']==s+[16] and a['closed'] and b['closed'] and not(a['remaining'] or b['remaining'])
    assert b['axis']==[2] and b['closure']['closed'] and b['closure']['scope']==b['scope']+[b['owner'],2]
    nodes={tuple(x['scope']):x for x in a['axes']};leaf={tuple(x['scope']):x for x in a['cases']}
    assert len(nodes)==len(a['axes'])==6 and len(leaf)==len(a['cases'])==51
    def expand(t):
        if t in leaf:
            assert leaf.pop(t)['closed'];return
        v=nodes.pop(t);assert len(set(v['initial']))==len(v['initial']) and v['strict_naked_tail']>max(v['initial'])
        for k in v['initial']:expand(t+(v['owner'],k))
    expand(tuple(a['scope']));assert not(nodes or leaf)
    whole(results,frontier,[12,48],'Continuation/FinishPairs.py')
    return results,frontier
