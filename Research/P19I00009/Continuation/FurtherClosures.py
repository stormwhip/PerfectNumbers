"""Bind exact additive continued cuts to the preceding frozen complement."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Progress import axis
from Advance import whole

JOBS={
    'h48p4':('B/H48QuarticWhole.py',('--check',),'B/H48QuarticWholeReceipt.json'),
    'h48p6':('B/H48Sextic.py',('--check',),'B/H48SexticReceipt.json'),
    'h48p12':('B/H48Twelve.py',('--check',),'B/H48TwelveReceipt.json'),
    'h48q30':('B/H48SquareLattice.py',('30','--check'),'B/H48Square30Receipt.json'),
    'h48q24':('B/H48SquareLattice.py',('24','--check'),'B/H48Square24Receipt.json'),
    'h48q28':('B/H48SquareLattice.py',('28','--check'),'B/H48Square28Receipt.json'),
    'h48q10':('B/H48Square10.py',('--check',),'B/H48Square10Receipt.json'),
    'h48hi':('B/H48SquareUpper.py',('--check',),'B/H48SquareUpperReceipt.json'),
    'h48q14':('B/H48Secondary14.py',('14','--check'),'B/H48Secondary14Receipt.json'),
    'h48q6':('B/H48Secondary14.py',('6','--check'),'B/H48Secondary6Receipt.json'),
    'v5zero24':('E/H1ZeroPair24.py',('--check',),'E/H1ZeroPair24Receipt.json'),
    'v5zero20':('E/H1ZeroPair20.py',('--check',),'E/H1ZeroPair20Receipt.json'),
    'x4':('A/X4AfterR15.py',('--cold',),'A/X4AfterR15Receipt.json'),
    'h10whole':('C/H10Whole.py',('--check',),'C/H10WholeReceipt.json'),
    'h16child':('C/H16LargeChild.py',('--check',),'C/H16LargeChildReceipt.json'),
    'h16more':('C/H16MoreCarrier.py',('--check',),'C/H16MoreCarrierReceipt.json'),
    'h16extra':('C/H16Extra.py',('--check',),'C/H16ExtraReceipt.json'),
    'h16last':('C/H16Extra.py',('--carrier','--check'),'C/H16ExtraCarrierReceipt.json'),
    'h42upper':('F/H42.py',('--check-upper',),'F/H42UpperReceipt.json'),
    'h42low':('F/H42LowCheck.py',('--check',),'F/H42LowReceipt.json'),
    'h42four':('F/H42Four.py',('--check',),'F/H42FourReceipt.json'),
    'h12whole':('C/H12Whole.py',('--check',),'C/H12WholeReceipt.json'),
}
B52=('Cut52','Close52V6','Close52V1','Close52V4','Part52High','Close52V10','Part52Low','Close52Q6','Close52Q4','Part52Tertiary','Close52Q2R6','Close52Last','Close52')
for k in B52:
    JOBS[k]=(f'B/{k}.py',('--check',),f'B/{k}Receipt.json')


def run_bundles(workers):
    def run(k):
        f,args,r=JOBS[k]
        many=f.startswith(('B/Cut52','B/Close52','B/Part52')) or k.startswith('h42')
        z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        if '--cold' in args:assert z.pop('cold');z['cold']=False
        assert z==json.loads((HERE/r).read_bytes()),f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS)))


def path(t):return 'Continuation/'+JOBS[t][0]


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells']
    p=c['12,48']; s=[12,48,int(p['owner'])]
    assert p['open']==[2,4,6,12]
    for h,k in ((4,'h48p4'),(6,'h48p6'),(12,'h48p12')):
        a=z[k]; assert a['scope']==s+[h] and a['closed'];axis(p,[h]);p['proofs'].append(path(k))
    q=40043070799
    for e,boxes,n in ((24,84,254),(28,98,318),(30,54,1604)):
        a=z[f'h48q{e}']; b=a['quadratic']
        assert a['scope']==s+[2,q,e] and a['proof']['scope']==a['scope'] and a['closed'] and not b['remaining']
        assert b['wide_classes']==boxes and b['checked']['polynomials']==n
    d=z['h48q10'];assert d['scope']==s+[2,q,10] and d['closed'] and d['axis']==[2,4]
    assert all(t['scope']==d['scope']+[d['owner'],h] and t['closed'] for h,t in zip(d['axis'],d['cases'],strict=True))
    d=z['h48hi']; assert d['scope']==s+[2,q] and d['axis']==list(range(2,43,2))
    assert [t['scope'][-1] for t in d['cases']]==d['closed_heights'] and all(t['scope'][:-1]==d['scope'] and t['closed'] for t in d['cases'])
    cut=[10,24,28,30,*d['closed_heights']]
    for e,k,ax in ((6,'h48q6',[2,4,6,8]),(14,'h48q14',[1,2,4])):
        a=z[k];assert a['scope']==s+[2,q,e] and a['closed'] and a['axis']==ax
        assert all(t['scope']==a['scope']+[a['owner'],h] and t['closed'] for h,t in zip(ax,a['cases'],strict=True));cut.append(e)
    left=sorted(subtract(set(d['axis']),cut));assert left==[2,4,8,16,18,20,22,26]
    c['12,48']['owner=2']=dict(coordinate='secondary_forced_owner_exponent',owner=str(q),
        open=left,closed=sorted(cut),proofs=[path(k) for k in ('h48hi','h48q6','h48q10','h48q14','h48q24','h48q28','h48q30')])
    p=c['18,1']['v3=0']
    for h,k in ((24,'v5zero24'),(20,'v5zero20')):
        a=z[k]; assert a['scope']==[18,1,0] and a['axis']=='v5' and a['parent']==p['open'] and a['closed']==[h]
        axis(p,[h]);assert a['remaining']==p['open'];p['proofs'].append(path(k))
    a=z['x4'];q=c['2,6']['nested']['scopes']['2,719850697,4']; g=q['sextic_owner']
    assert a['after']=='05101ee1' and a['key']==[19,30] and a['budget_exponent']==2400 and not a['new_original_exclusions']
    assert a['scope'][:5]==[2,6,2,719850697,4] and a['scope'][-1]==6 and q['remaining']==[6]
    assert str(a['sextic_owner'])==g['owner'] and len(g['open'])==17
    start=set(g['open'])
    for r,n,tag in zip(a['steps'],(13,10,8,5,3),('Thirteen','Ten','Eight','Five','Three'),strict=True):
        assert r['packet']==tag and len(r['remaining'])==n and set(r['remaining'])<start
        start=set(r['remaining'])
    assert sorted(start)==a['sextic_remaining']==[2,4,8]
    g['open']=a['sextic_remaining']; g['proofs'].append(path('x4'))

    p=c['12,52']; s=[12,52,int(p['owner'])]; a=z['Cut52']
    assert a['scope']==s[:2] and a['owner']==s[-1] and a['prior_cuts']==p['closed']==[38] and not a['whole_closed']
    axis(p,a['closed_heights']);assert p['open']==a['remaining']==[1,2,4,6,10]
    ks=('Cut52','Close52V6','Close52V1','Close52V4','Part52High','Close52V10','Part52Low','Close52Q6','Close52Q4')
    assert a['prior_required']=='Mid.py --accepted'
    for old,new in zip(ks,ks[1:]):assert z[new]['prior_required']==old+'.py --check' and not z[new]['whole_closed']
    for h,k in ((6,'Close52V6'),(1,'Close52V1'),(4,'Close52V4'),(10,'Close52V10')):
        a=z[k];assert a['scope']==s+[h] and a['closed'];axis(p,[h]);assert p['open']==a['primary_remaining']
    assert p['open']==[2]
    a=z['Part52High']; b=z['Part52Low']; d=z['Close52Q6']; q=40043070799
    assert a['scope']==s[:2] and a['primary_remaining']==[2,10]
    q0,q1=(a['by_primary'][str(j)] for j in (2,10))
    assert q1['remaining']==[2] and q1['owner']==z['Close52V10']['secondary_owner'] and q1['spectrum']==z['Close52V10']['secondary_exhausted']
    assert q0['owner']==b['secondary_owner']==q and b['scope']==s+[2]
    assert d['scope']==s+[2,q,6] and d['closed'] and d['tertiary_exhausted']==[2,4,6,8]
    cl=q0['covered']+b['secondary_closed']+[6]; y=sorted(subtract(set(q0['spectrum']),cl));assert y==d['secondary_remaining']==[2,4,8]
    d=z['Close52Q4'];assert d['closed'] and d['scope']==s+[2,q,4] and len(d['tertiary_exhausted'])==14 and len(d['fourth_exhausted'])==11
    cl.append(4);assert sorted(subtract(set(y),[4]))==d['secondary_remaining']==[2,8]
    p.setdefault('proofs',[p['proof']]).extend(map(path,ks)); del p['proof']
    p['owner=2']=dict(coordinate='secondary_forced_owner_exponent',owner=str(q),open=d['secondary_remaining'],closed=sorted(cl),proofs=list(map(path,ks[-5:])))
    a=z['Close52'];assert a['scope']==s[:2] and a['primary_owner']==s[-1] and a['secondary_owner']==q
    assert a['closed'] and a['whole_closed'] and not a['remaining']
    assert a['prior_required']==['Mid.py --accepted',*(k+'.py --check' for k in B52[:-1])]
    assert set(a['primary_exhausted'])==set(p['closed'])|{2} and a['secondary_exhausted']==q0['spectrum']
    assert [len(a[k+'_exhausted']) for k in ('primary','secondary','tertiary','fourth','fifth','sixth')]==[29,20,26,9,13,6]
    whole(results,frontier,s[:2],path('Close52'))
    a=z['h10whole'];p=c['18,10'];s=[18,10]
    assert a['scope']==s and a['owner']==p['owner'] and a['closed'] and p['open']==[4]
    assert a['axis']==a['exact_heights_excluded']==[1,2,4,5,6,8,9,10,12,13] and a['tail']==27 and len(a['cold_stages'])==6
    whole(results,frontier,s,path('h10whole'))

    p=c['18,16'];s=[18,16,int(p['owner']),2];g=p['owner=2'];assert g['owner']=='17569' and len(g['open'])==28
    ks=('h16child','h16more','h16extra','h16last');cuts=[]
    for k in ks[:-1]:
        a=z[k];assert a['scope']==s and all(t['closed'] and t['scope'][:5]==s+[17569] for t in a['cuts'])
        assert [t['scope'][-1] for t in a['cuts']]==a['exact_heights_excluded'];cuts+=a['exact_heights_excluded']
    a=z[ks[-1]];assert a['scope']==s+[17569,16] and a['closed']
    axis(g,[*cuts,16]);assert g['open']==[2,4,6,8,10,14,24,28,32,36,38,48,50,54,64];g['proofs'].extend(map(path,ks))
    a,b,d=(z[k] for k in ('h42upper','h42low','h42four')); p=a['primary']; s=[12,42]; o=p['owner']
    assert a['scope']==b['scope']==s and b['primary']==p and p['first_unaffordable']==83 and len(p['spectrum'])==31
    assert not (a['closed'] or b['whole_cell']) and a['remaining']==b['upper_complement']
    assert sorted(subtract(set(p['spectrum']),a['closed_heights']))==a['remaining']
    assert sorted(subtract(set(a['remaining']),b['direct_low_closed']))==b['remaining_after_direct']
    assert d['scope']==s+[o,b['separately_verified_L4']] and d['closed'] and b['separately_verified_L4']==4
    cl=a['closed_heights']+b['direct_low_closed']+[4]; left=sorted(subtract(set(p['spectrum']),cl));assert left==[1,2,5,6,8,9,10,12,16]
    assert '12,42' not in c and 42 in frontier['seconds_remaining']['12']
    c['12,42']=dict(coordinate='forced_owner_exponent',owner=str(o),open=left,closed=sorted(cl),tail=p['first_unaffordable'],
                    proofs=list(map(path,('h42upper','h42low','h42four'))))
    a=z['h12whole'];p=c['18,12'];s=[18,12]
    assert a['scope']==s and a['owner']==p['owner'] and a['closed'] and p['open']==[4,6]
    assert a['axis']==a['exact_heights_excluded']==list(range(2,27,2)) and a['tail']==54
    assert set(p['open'])<set(a['axis']) and len(a['cold_stages'])==7
    whole(results,frontier,s,path('h12whole'))
    return results,frontier
