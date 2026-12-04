"""Exact follow-on branches from the narrowed f=12 and f=18 complements."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Advance import whole

JOBS={
    'h16_12':('F/H16Partial.py',('--check',),'F/H16PartialReceipt.json',True),
    'h16_six':('F/H16SixQuadratic.py',('--check',),'F/H16SixQuadraticReceipt.json',False),
    'h18upper':('F/H18NestedUpper.py',('--check',),'F/H18NestedUpperReceipt.json',True),
    'h18q4':('F/H18Q4Quadratic.py',('--check',),'F/H18Q4QuadraticReceipt.json',True),
    'h16deep':('C/H16DeepCompose.py',('--check',),'C/H16DeepComposeReceipt.json',False),
    'h16whole':('C/H16Whole.py',('--check',),'C/H16WholeReceipt.json',False),
    'h34quartic':('B/H34QuarticWhole.py',('--check',),'B/H34QuarticWholeReceipt.json',False),
}


def run_bundles(workers):
    def run(t):
        f,args,r,many=t;z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        assert z==json.loads((HERE/r).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];k='12,16';s=[12,16];a=z['h16_12'];b=z['h16_six']
    assert a['scope']==s and not a['closed'] and k not in c and 16 in frontier['seconds_remaining']['12']
    p,q,w=(a[x] for x in ('primary','secondary','tertiary'))
    def axis(row,closed):
        return sorted(subtract(set(row['spectrum']),list(map(int,closed))))
    assert axis(p,a['primary_closed'])==[2,4,6] and axis(q,a['nested_closed'])==[1,2] and axis(w,a['euler_closed'])==[2]
    assert b['scope']==s+[p['owner'],6] and b['closed'] and b['remaining']==0 and len(b['wide_cuts'])==8 and not any(x['count'] for x in b['wide_cuts'])
    assert a['remaining']==[[2,1,2],[2,2],[4],[6]]
    c[k]=dict(coordinate='forced_owner_path',owners=[str(x['owner']) for x in (p,q,w)],open_paths=[[2,1,2],[2,2],[4]],closed_paths=[[6]],
              proofs=['Continuation/F/H16Partial.py','Continuation/F/H16SixQuadratic.py'])

    h=c['12,18'];a=z['h18upper'];b=z['h18q4'];s=[12,18,int(h['owner']),2];q=a['secondary']
    assert h['open']==[2,4,6] and a['scope']==s and not a['closed'] and q['first_unaffordable']==25
    assert q['spectrum']==list(range(2,13,2)) and axis(q,a['closed_heights'])==a['remaining']==[2,4]
    assert b['scope']==s+[q['owner'],4] and b['closed'] and b['remaining']==0 and b['cuts']=={'linear_cofactor':92,'arithmetic':129}
    h['owner=2']=dict(coordinate='forced_owner_exponent',owner=str(q['owner']),open=[2],closed=[4,6,8,10,12],
                      proofs=['Continuation/F/H18NestedUpper.py','Continuation/F/H18Q4Quadratic.py'])

    h=c['18,16'];p=h['owner=2'];r=p['owner=2'];q=r['owner=2'];s=[18,16]
    assert h['open']==p['open']==r['open']==[2] and r['owner']=='38011' and q['owner']=='1321'
    a=z['h16deep'];b=z['h16whole'];assert a['scope']==s+[int(h['owner']),2,int(p['owner']),2,38011,2]
    assert a['remaining']==[2] and not a['closed'] and a['owner']==1321 and len(a['exact_heights_excluded'])==81
    assert set(a['exact_heights_excluded'])==set(q['closed'])|(set(q['open'])-{2})
    assert b['scope']==s and b['closed_cells']==[s] and b['closed'] and b['primary']['owner']==h['owner'] and not b['primary']['remaining']
    whole(results,frontier,s,'Continuation/C/H16Whole.py')

    h=c['12,34'];p=h['owner=2'];a=z['h34quartic'];s=[12,34,int(h['owner']),2,int(p['owner']),4]
    assert h['open']==[2] and p['open']==[2,4] and a['scope']==s and a['closed'] and not a['remaining']
    assert len(a['axis'])==11 and [t['scope'] for t in a['leaves'] if t['closed']]==[s+[a['owner'],e] for e in a['axis']]
    p['open']=[2];p['closed']=sorted([*p['closed'],4]);p['proofs']=[p.pop('proof'),'Continuation/B/H34QuarticWhole.py']
    return results,frontier
