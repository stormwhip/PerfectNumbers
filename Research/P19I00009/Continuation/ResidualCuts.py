"""Additional exact cuts without deducting an enclosing second cell."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command
from Progress import axis

JOBS={
    'h1':('Lead/H1EighteenEnd.py',('--check',),'Lead/H1EighteenEndReceipt.json',False),
    'c4':('C/H4Axis.py',('--check',),'C/H4AxisReceipt.json',False),
    'c4odd':('C/H4Odd.py',('--check',),'C/H4OddReceipt.json',False),
    'f14p8':('F/H14EightCheck.py',('--check',),'F/H14EightReceipt.json',True),
    'f14p2q1':('F/H14FixedCheck.py',('--check','2'),'F/H14FixedTwoReceipt.json',True),
    'f14fixed4':('F/H14FixedFour.py',('--check',),'F/H14FixedFourReceipt.json',False),
    'x4q2g':('A/X4Q2GeometryCut.py',('--cold','--check'),'A/X4Q2GeometryCutReceipt.json',False),
    'x4q2m':('A/X4Q2MiddleCut.py',('--cold','--check'),'A/X4Q2MiddleCutReceipt.json',False),
    'x4q4':('A/X4LowFourSixOnly.py',('--cold','--check'),'A/X4LowFourSixOnlyReceipt.json',False),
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
    c=frontier['refined_cells'];a=z['h1'];p=c['18,1']['v3=18']
    assert len(p['open'])==23 and a['scope']==[18,1,18] and a['tail']==1370 and a['axis_size']==174
    assert a['cutoff']==1301 and a['five_scale']==125 and len(a['closed'])==19
    assert [t['v5'] for t in a['results'] if t['closed']]==a['closed'];axis(p,a['closed'])
    assert p['open']==[6,10,12,16];p['proofs'].append('Continuation/Lead/H1EighteenEnd.py')

    a=z['c4'];h=c['18,4'];s=[18,4];assert a['scope']==s and a['owner']==int(h['owner']) and not a['closed']
    assert a['tail']==h['tail']==135 and a['axis']==h['prior'] and len(a['axis'])==50
    cuts=set(a['exact_heights_excluded']);assert len(cuts)==27 and set(h['closed'])<=cuts
    axis(h,sorted(cuts-set(h['closed'])));assert h['open']==a['remaining'] and len(h['open'])==23
    a=z['c4odd'];assert a['scope']==s and a['owner']==int(h['owner']) and a['axis']==h['prior'] and a['tail']==h['tail']
    assert a['exact_heights_excluded']==[13,17,25,33,37];axis(h,a['exact_heights_excluded']);assert len(h['open'])==18
    h['proofs']=[h.pop('proof'),'Continuation/C/H4Axis.py','Continuation/C/H4Odd.py']

    a=z['f14p8'];h=c['12,14'];assert a['scope']==[12,14,int(h['owners'][0]),8] and a['closed'] and not a['remaining']
    assert len(a['secondary']['spectrum'])==6 and str(a['secondary']['owner'])==h['owners'][1] and a['leaves']==9 and a['carrier_crt']==24984
    assert h['open_paths']==[[2,1],[2,2],[2,4],[6],[8],[10]];h['open_paths'].remove([8]);h['proofs']=[h.pop('proof'),'Continuation/F/H14EightCheck.py']
    a=z['f14p2q1'];assert a['scope']==[12,14,int(h['owners'][0]),2,int(h['owners'][1]),1] and not a['closed']
    p=a['split'];assert p['spectrum']==[2,4,6,8,10] and p['first_unaffordable']==24 and sorted(set(p['spectrum'])-set(map(int,a['cut'])))==a['remaining']==[2,4]
    b=z['f14fixed4'];assert b['scope']==a['scope']+[p['owner'],4] and b['closed'] and b['why']=='fixed_euler' and b['floor']==2463
    h['owners'].append(str(p['owner']));h['open_paths']=[[2,1,2]]+h['open_paths'][1:]
    h['proofs'].extend(['Continuation/F/H14FixedCheck.py','Continuation/F/H14FixedFour.py'])

    a=z['x4q2g'];h=c['2,6']['nested']['scopes']['2,719850697,4']['sextic_owner'];q=h['owner=2'];p=q['axes']['331711']
    assert a['scope']==[2,6,2,719850697,4,23280019128724694477380389391,6,25439,2] and h['open']==[2,4]
    assert a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    assert a['owner']==331711 and a['initial']==p['open'] and a['cut']==[28,30]
    axis(p,a['cut']);assert p['open']==a['remaining'];q['proofs'].append('Continuation/A/X4Q2GeometryCut.py')
    b=z['x4q2m'];assert b['scope']==a['scope'] and b['key']==[19,30] and b['budget_exponent']==2400 and not b['new_original_exclusions']
    for x,cut in ((331711,[18,22]),(418699,[18])):
        u=b['branches'][str(x)];p=q['axes'][str(x)];assert u['owner']==x and u['scope']==b['scope'] and u['initial']==p['open'] and u['cut']==cut
        axis(p,cut);assert p['open']==u['remaining']
    q['proofs'].append('Continuation/A/X4Q2MiddleCut.py')
    a=z['x4q4'];p=h['owner=4'];u=p['owner=2'];assert a['scope']==b['scope'][:-1]+[4,int(p['owner']),2] and a['owner']==int(u['owner'])
    assert a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions'] and a['initial']==u['open']==[6,10] and a['cut']==[10]
    axis(u,a['cut']);assert u['open']==a['remaining']==[6];u['proofs']=[u.pop('proof'),'Continuation/A/X4LowFourSixOnly.py']
    return results,frontier
