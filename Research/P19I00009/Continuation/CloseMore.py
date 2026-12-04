"""Close f12/h12 by exact local replay and bind freshly verified scoped cuts."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Advance import whole
from Progress import axis

JOBS={
    'b12':('B/Close12.py',('--check',),'B/Close12Receipt.json',True),
    'f10':('F/H10Cheap.py',(),'F/H10CheapReceipt.json',False),
    'f10upper':('F/H10Upper.py',('--check',),'F/H10UpperReceipt.json',True),
    'f10four':('F/H10FourCheck.py',('--check',),'F/H10FourReceipt.json',True),
    'h34s6':('B/H34SquareSix.py',('--check',),'B/H34SquareSixReceipt.json',False),
    'c2':('C/H2Axis.py',('--check',),'C/H2AxisReceipt.json',False),
    'd6p12':('D/H6P12Whole.py',(),'D/H6P12WholeReceipt.json',False),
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
    c=frontier['refined_cells'];a=z['b12'];s=[12,12]
    assert a['scope']==s and a['whole_closed'] and not a['remaining'] and not a['final_remaining']
    assert a['final_scope']==s+[323382274313407144048000796065811867181823,4,15243971160007937332530551,2]
    assert a['final_owner']==6613315088549458614727082179 and a['final_spectrum']==list(range(2,17,2))
    assert a['nested_spectra']=={'2':list(range(2,15,2)),'4':[1,2,4,5]} and len(set(a['prior_replayed']))==11
    assert '12,12' not in c;c['12,12']={};whole(results,frontier,s,'Continuation/B/Close12.py')

    a=z['f10'];s=[12,10];assert a['scope']==s and not a['closed'] and '12,10' not in c and 10 in frontier['seconds_remaining']['12']
    scopes=(('primary',s),('euler',s+[a['primary']['owner'],1]),('square',s+[a['primary']['owner'],2]));p={}
    for (k,scope),n,u,v in zip(scopes,(14,18,15),a['closed_heights'],a['remaining'],strict=True):
        w=a[k];cuts=sorted(map(int,u));assert sorted(subtract(set(w['spectrum']),cuts))==v and len(v)==n
        p[k]=dict(scope=scope,owner=str(w['owner']),open=v,closed=cuts,tail=w['first_unaffordable'])
    b=z['f10upper'];assert b['scope']==s and b['primary']==a['primary'] and not b['closed']
    assert set(map(int,a['closed_heights'][0]))<=set(map(int,b['closed_heights']))
    axis(p['primary'],sorted(set(map(int,b['closed_heights']))-set(p['primary']['closed'])))
    assert p['primary']['open']==b['remaining']==[1,2,4,6,8,10]
    w=z['f10four'];assert w['scope']==s+[a['primary']['owner'],4] and w['closed'] and not w['remaining']
    assert w['split']['spectrum']==[1,2,4,5,6,8,9,10] and w['leaves']==13 and w['fourth_carrier_crt']==[1548,14]
    axis(p['primary'],[4]);assert p['primary']['open']==[1,2,6,8,10]
    c['12,10']=dict(coordinate='primary_and_exact_child_axes',axes=p,
                    proofs=['Continuation/F/H10Cheap.py','Continuation/F/H10Upper.py','Continuation/F/H10FourCheck.py'])

    a=z['h34s6'];h=c['12,34'];p=h['owner=2'];q=40043070799;s=[12,34,int(h['owner']),2,int(p['owner']),2,q,6]
    assert h['open']==p['open']==[2] and a['scope']==s and a['closed'] and not a['remaining'] and a['axis']==[2,4,6]
    assert len(a['leaves'])==3 and all(t['closed'] and t['scope']==s+[a['owner'],e] for t,e in zip(a['leaves'],a['axis'],strict=True))
    prior=a['parent_axis'];assert prior==list(range(2,39,2)) and a['parent_owner']==q
    p['owner=2']=dict(coordinate='forced_owner_exponent',owner=str(q),open=sorted(subtract(set(prior),[6])),closed=[6],
                                             proof='Continuation/B/H34SquareSix.py')

    a=z['c2'];h=c['18,2'];assert a['scope']==[18,2] and a['owner']==int(h['owner'])==206803 and not a['closed']
    assert a['tail']==h['tail']==183 and a['axis']==h['prior'] and len(a['axis'])==45
    cut=a['exact_heights_excluded'];assert len(cut)==26 and sorted(subtract(set(a['axis']),cut))==a['remaining']
    new=sorted(set(cut)&set(h['open']));h['open']=sorted(subtract(set(h['open']),new));h['closed']=sorted(set(h['closed'])|set(new))
    assert len(h['open'])==18 and 84 not in h['open'];h['proofs']=[h.pop('proof'),'Continuation/C/H2Axis.py']

    a=z['d6p12'];h=c['18,6'];s=[18,6,int(h['owner']),12]
    assert h['open']==[10,12] and a['scope']==s and not a['whole_second_cells_closed']
    q=a['downstream_q2'];j=q['downstream_j2'];v=q['owner'];w=a['owner']
    assert q['scope']==s+[w,2] and j['scope']==q['scope']+[v,2]
    assert all(x['closed'] and not x['remaining'] and x['initial']==x['excluded'] and len(x['initial'])==n and x['strict_naked_tail']==tail
               for x,n,tail in ((a,20,56),(q,11,45),(j,7,29)))
    axis(h,[12]);h['proofs'].append('Continuation/D/H6P12Whole.py')
    return results,frontier
