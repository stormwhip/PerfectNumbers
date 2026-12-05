"""Independent newer exact h2 and other scoped cuts after ScopeCuts."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract
from Progress import axis

JOBS={
    'h2v18':('C/H2Desc18Whole.py',('--check',),'C/H2Desc18WholeReceipt.json',False),
    'h2v16q2':('C/H2Desc16Child.py',('--check',),'C/H2Desc16ChildReceipt.json',False),
    'h2high':('C/H2HighTriple.py',('--check',),'C/H2HighTripleReceipt.json',False),
    'h4high':('C/H4HighTriple.py',('--check',),'C/H4HighTripleReceipt.json',False),
    'h10p1upper':('F/H10P1Upper.py',('--check',),'F/H10P1UpperReceipt.json',True),
    'h10p1four':('F/H10P1C4Check.py',('--check',),'F/H10P1C4Receipt.json',True),
    'h10p2upper':('F/H10TwoUpper.py',('--check',),'F/H10TwoUpperReceipt.json',True),
    'h10p2four':('F/H10TwoFour.py',('--check',),'F/H10TwoFourReceipt.json',True),
    'h10p2ten':('F/H10TwoTen.py',('--check',),'F/H10TwoTenReceipt.json',False),
    'h10p2nine':('F/H10TwoNine.py',('--check',),'F/H10TwoNineReceipt.json',False),
    'h10p2five':('F/H10TwoFiveCheck.py',('--check',),'F/H10TwoFiveReceipt.json',True),
    'h8high':('B/Part08High.py',('--check',),'B/Part08HighReceipt.json',True),
    'h8more':('B/Part08More.py',('--check',),'B/Part08MoreReceipt.json',True),
    'h30':('B/Scoped30.py',('--check',),'B/Scoped30Inventory.json',False),
}


def run_bundles(workers):
    def run(t):
        f,args,r,many=t;z=command(HERE/f,*args,lines=many)
        if many:z=z[-1]
        expected=json.loads((HERE/r).read_bytes())
        if r.endswith('Inventory.json'):expected=expected['expected_cold_summary']
        assert z==expected,f
        return z
    with ThreadPoolExecutor(max_workers=workers) as e:
        return dict(zip(JOBS,e.map(run,JOBS.values())))


def apply(results,frontier,z):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    c=frontier['refined_cells'];h=c['18,2'];a=z['h2v18'];b=h['owner=18'];s=[18,2,int(h['owner']),18]
    assert a['scope']==s and a['closed'] and not a['remaining'] and a['axis']==a['exact_heights_excluded']==[2,4]
    assert a['owner']==int(b['owner']) and a['tail']==b['tail']==11 and b['open']==[2] and b['closed']==[4]
    assert a['terminal']['scope']==s+[a['owner'],2] and a['terminal']['closed']
    axis(h,[18]);del h['owner=18'];assert len(h['open'])==17 and len(h['closed'])==28
    h['proofs'].append('Continuation/C/H2Desc18Whole.py')

    a=z['h2v16q2'];p=h['owner=16'];s=[18,2,int(h['owner']),16,int(p['owner']),2]
    assert a['scope']==s and a['closed'] and not a['remaining'] and a['axis']==a['exact_heights_excluded']==[1,2,4,5,6] and a['tail']==15
    assert [x['scope'] for x in a['cuts'] if x['closed']]==[s+[a['owner'],v] for v in a['axis']]
    axis(p,[2]);assert p['open']==[1,4,6];p['proofs']=[p.pop('proof'),'Continuation/C/H2Desc16Child.py']

    for ckey,which,heights,counts,script in (
        ('18,2','h2high',[48,52,58],(14,31),'H2HighTriple.py'),
        ('18,4','h4high',[40],(17,33),'H4HighTriple.py')):
        h=c[ckey];a=z[which];s=list(map(int,ckey.split(',')))
        assert a['scope']==s and a['owner']==int(h['owner']) and a['exact_heights_excluded']==heights
        assert [v['scope'] for v in a['cuts'] if v['closed'] and v['triple']['closed']]==[s+[a['owner'],j] for j in heights]
        axis(h,heights);assert (len(h['open']),len(h['closed']))==counts;h['proofs'].append('Continuation/C/'+script)

    h=c['12,10'];p=h['axes']['primary'];s=[12,10,int(p['owner'])]
    assert p['open']==[1,2,6,10]
    for k,e,rem,cuts,files in (
        ('euler',1,[2,6,8,10,12,16,18],[(4,'h10p1four')],['H10P1Upper.py','H10P1C4Check.py']),
        ('square',2,[1,2,6,8],[(4,'h10p2four'),(5,'h10p2five'),(9,'h10p2nine'),(10,'h10p2ten')],['H10TwoUpper.py','H10TwoFour.py','H10TwoFiveCheck.py','H10TwoNine.py','H10TwoTen.py'])):
        w=h['axes'][k];a=z['h10p1upper' if e==1 else 'h10p2upper'];r=a['split']
        assert a['scope']==w['scope']==s+[e] and not a['closed'] and int(w['owner'])==r['owner'] and w['tail']==r['first_unaffordable']
        assert r['spectrum']==sorted(w['open']+w['closed']) and set(a['remaining'])<=set(w['open'])
        axis(w,sorted(subtract(set(w['open']),a['remaining'])));assert w['open']==a['remaining']
        for height,name in cuts:
            v=z[name];assert v['scope']==s+[e,r['owner'],height] and v['closed']
            if name=='h10p2nine':assert v['why']=='fixed_euler' and v['floor']==3298
            else:assert not v['remaining']
            axis(w,[height])
        assert w['open']==rem;h['proofs'].extend('Continuation/F/'+f for f in files)

    a=z['h8high'];b=z['h8more'];s=[12,8];k='12,8'
    assert k not in c and 8 in frontier['seconds_remaining']['12'] and a['scope']==b['scope']==s and a['owner']==b['owner']==101704394863
    assert not(a['whole_closed'] or b['whole_closed']) and len(a['spectrum'])==31 and b['prior_required']=='Part08High.py --check'
    assert sorted(subtract(set(a['spectrum']),a['exclusions']))==a['remaining'] and len(a['exclusions'])==15
    assert sorted(subtract(set(a['remaining']),b['more_exclusions']))==b['remaining'] and len(b['remaining'])==13
    c[k]=dict(coordinate='forced_owner_exponent',owner=str(a['owner']),prior=a['spectrum'],open=b['remaining'],closed=sorted(a['exclusions']+b['more_exclusions']),proofs=['Continuation/B/Part08High.py','Continuation/B/Part08More.py'])

    a=z['h30'];k='12,30';s=[12,30];x=a['owner'];root=a['root_remaining'];live=a['live_scopes']
    assert k not in c and 30 in frontier['seconds_remaining']['12'] and a['scope']==s and x==8991439855519813 and not a['whole_closed']
    assert root==[1,2,12] and len(a['root_excluded'])==24 and not set(root)&set(a['root_excluded'])
    assert len(live)==len({tuple(p) for p in live})==11 and all(p[:3]==s+[x] for p in live) and {p[3] for p in live}==set(root)
    c[k]=dict(coordinate='forced_owner_exponent',owner=str(x),open=root,closed=a['root_excluded'],live_scopes=live,proof='Continuation/B/Scoped30.py')
    return results,frontier
