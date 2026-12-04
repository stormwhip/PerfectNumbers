"""Close additional full second cells only after all exact owner axes are exhausted."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Advance import whole


def run_bundles(workers):
    jobs={'h18':('C/H18Whole.py',('--check',),'C/H18WholeReceipt.json',False),
          'h54':('F/Close54.py',('--check',),'F/Close54Receipt.json',True),
          'dinterior':('D/H6InteriorDirect.py',(),'D/H6InteriorDirectReceipt.json',False),
          'q8h60':('B/H60Lattice.py',('--check',),'B/H60LatticeReceipt.json',True)}
    def run(job):
        f,args,r,many=job
        v=command(HERE/f,*args,lines=many)
        if many:v=v[-1]
        assert v==json.loads((HERE/r).read_bytes()),f
        return v
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(run,jobs.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    cell=frontier['refined_cells']
    a=z['h18']; p=cell['18,18']; q=p['owner=2']; r=q['owner=2']
    assert a['scope']==[18,18] and a['closed_cells']==[[18,18]]
    assert [v['owner'] for v in a['axes']]==[p['owner'],q['owner'],r['owner']]
    assert p['open']==r['open']==[2] and q['open']==[2,4,6]
    assert all(not v['remaining'] for v in a['axes'])
    root=[18,18,int(p['owner']),2,int(q['owner'])]
    assert [w['scope'] for w in a['terminal_roles']]==[root+[2,int(r['owner']),2],root+[4],root+[6]]
    assert all(w['closed_roles']==['other','exterior_named','interior','exterior_unnamed'] for w in a['terminal_roles'])
    whole(results,frontier,[18,18],'Continuation/C/H18Whole.py')

    a=z['h54']; p=cell['12,54']
    assert (a['f'],a['h'])==(12,54) and a['closed'] and not a['remaining']
    assert a['primary']['owner']==int(p['owner']) and sorted(p['open']+p['closed'])==a['primary']['spectrum']
    ps,qs,rs=(a[k]['spectrum'] for k in ('primary','secondary','tertiary'))
    expected=sorted([(x,) for x in ps if x!=2]+[(2,x) for x in qs if x!=2]+[(2,2,x) for x in rs])
    assert 2 in ps and 2 in qs and [list(v) for v in expected]==a['covered'] and len(expected)==30
    whole(results,frontier,[12,54],'Continuation/F/Close54.py')

    h=cell['18,6']; q=h['owner=6']; p=q['owner=2']; a=z['dinterior']
    assert 6 in h['open'] and q['open']==[2]
    assert a['scope']==[18,6,int(h['owner']),6,int(q['owner']),2] and a['role']=='interior_unnamed_linear_euler'
    assert a['closed_interior'] and a['bands']==a['certified']==230 and not a['pending']
    p['closed_interior']={'role':a['role'],'proof':'Continuation/D/H6InteriorDirect.py'}

    h=cell['12,60']; q=h['owner=2']; p=q['owner=8']; a=z['q8h60']
    assert a['scope']==[12,60,int(h['owner']),2,int(q['owner']),8] and a['closed'] and not a['whole_h60_closed']
    assert int(p['owner'])==a['tertiary_owner'] and p['open']==a['tertiary_lattice']==[2,6]
    assert sorted(p['closed']+p['open'])==a['tertiary_covered']==p['prior']
    q['open']=sorted(subtract(set(q['open']),[8])); assert q['open']==a['secondary_remaining']==[2,4]
    q['closed']=sorted(q['closed']+[8]); q['closed_height_proofs']={'8':'Continuation/B/H60Lattice.py'}
    del q['owner=8']
    return results,frontier
