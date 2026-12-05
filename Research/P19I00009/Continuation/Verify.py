"""Independent entry for the continuation and its inherited exact frontier.

No scope is removed because a receipt says 'closed': invoke the designated
checker, reconstruct its scope, and only then take a typed set difference.
"""
from pathlib import Path
from hashlib import sha256
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

HERE=Path(__file__).resolve().parent
H=HERE.parent
BASE='18eececb249bbd6ecc31f5e493714d765d6ad57a'
KEY=[19,30]
SHARD='P19_I00009'
PIN='392847a789bcb69256aebb795da4f2de1083fa740c1b1583e8af2eab7d0455ac'


def command(path,*args,lines=False):
    argv=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*map(str,args)]
    print('RUN',*argv[6:],file=sys.stderr,flush=True)
    r=subprocess.run(argv,check=True,stdout=subprocess.PIPE,text=True)
    value=[json.loads(s) for s in r.stdout.splitlines()] if lines else json.loads(r.stdout)
    print('OK ',path.name,*args,file=sys.stderr,flush=True)
    return value


def json_shape(value):
    """Normalize tuples and integer dict keys exactly as the published JSON does."""
    return json.loads(json.dumps(value,sort_keys=True))


def snapshot(cold_baseline):
    raw=(H/'Coverage.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==PIN
    old=json.loads(raw)
    assert old['key']==KEY and old['status']=='OPEN' and old['firsts_remaining']==[2,12,18]
    if cold_baseline:
        new=command(H/'Verify.py')
        assert old==new
    return old


def subtract(whole,cuts):
    gone=set(cuts)
    assert len(cuts)==len(gone) and gone<=whole
    return whole-gone


def run_bundles(workers):
    jobs={
        'shard':(H/'ShardBaseline.py',(),False),
        'h1':(HERE/'Lead/H1Coverage.py',(),False),
        'h1_pos':(HERE/'E/H1PositiveVerify.py',(),False),
        'h1_66':(HERE/'Lead/H1Factor5.py',(66,'--cutoffs',701),False),
        'v5':(HERE/'E/H1Five.py',('--check',),False),
        'near':(HERE/'E/H1FiveNear.py',('--check',),False),
        'carrier':(HERE/'E/H1CarrierTail.py',('--check',),False),
        'square':(HERE/'E/H1DominantSquare.py',('--check',),False),
        'a':(HERE/'A/Frontier.py',('--cold','--cold-x12-parent','--cold-x26','--cold-anchor22-x8','--cold-anchor22-x10','--cold-anchor22-x12'),False),
        'f54':(HERE/'F/H54.py',('--low',),True),
        'f54_high':(HERE/'F/H54High.py',(),True),
        'f50':(HERE/'F/H50.py',('--check',),True),
        'f64':(HERE/'F/Close64.py',('--check',),True),
        'h70':(HERE/'B/Close70.py',('--cold-history','--check'),True),
        'h38':(HERE/'B/Cut38.py',(),True),
        'mid':(HERE/'B/Mid.py',('--accepted',),True),
        'mid_next':(HERE/'B/MidNext.py',('--check',),True),
        'c':(HERE/'C/Verify.py',(18,20,24,26,28,'--check'),False),
        'h18':(HERE/'C/H18.py',('--check',),False),
        'h18_finer':(HERE/'C/H18Finer.py',('--check',),False),
        'h18_third':(HERE/'C/H18Third.py',('--check',),False),
        'h20_high':(HERE/'C/H20High.py',('--check',),False),
        'h20_eight':(HERE/'C/H20Eight.py',('--check',),False),
        'h22':(HERE/'C/H22Whole.py',('--check',),False),
    }
    def run(item):
        path,args,line=item
        z=command(path,*args,lines=line)
        return z[-1] if line and path.name not in ('H54.py','H54High.py') else z
    if workers==1:
        return {key:run(job) for key,job in jobs.items()}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        items={k:ex.submit(run,j) for k,j in jobs.items()}
        return {k:f.result() for k,f in items.items()}


def replay(cold_baseline,workers=1):
    assert __debug__
    z=run_bundles(workers)
    shard=z['shard']
    assert shard['shard']==SHARD and shard['key']==KEY and shard['shard_remaining']==[KEY]
    old=snapshot(cold_baseline)
    seconds={(int(f),h) for f,hs in old['seconds_remaining'].items() for h in hs}
    h6={tuple(x) for x in old['h6_triples_remaining']}
    assert len(seconds)==46 and len(h6)==17 and (2,6) in seconds
    closed_seconds=[]; closed_h6=[]
    pending={}
    h1=z['h1']
    assert h1['scope']==[18,1] and h1['split']=='v3' and (18,1) in seconds
    assert not h1['whole_cell_closed'] and h1['open'] and h1['tail']==2048, h1.get('tail')
    assert h1['open']==sorted(subtract(set(h1['initial']),h1['removed']))
    h1_pos=z['h1_pos']
    (h1_66,)=z['h1_66']
    assert h1_pos['closed_v3']==[52,58,60] and h1_pos['counts']==[137,168,168]
    assert h1_66['scope']==[18,1,66] and h1_66['owner']==5 and h1_66['prior']==168 and h1_66['closed']
    assert not h1_66['remaining'] and len({e for e,_ in h1_66['cut']})==168
    rest_h1=sorted(subtract(set(h1['open']),h1_pos['closed_v3']+[66]))
    pending['18,1']={'coordinate':['v3'],'open':rest_h1,
                    'proofs':['Continuation/Lead/H1Coverage.py','Continuation/E/H1PositiveVerify.py','Continuation/Lead/H1Factor5.py']}
    v5=z['v5']
    assert v5['scope']==[18,1,0] and v5['target']==5 and 0 in h1['open'] and v5['open']
    five_live=[e for e,_ in v5['open']]
    assert five_live==sorted(subtract(set(range(2,v5['strict_tail'],2)),list(map(int,v5['excluded']))))
    near=z['near']
    assert near['scope']==v5['scope'] and near['target']==5 and near['prior']==len(five_live)
    assert set(map(int,near['results']))=={e for e,floor in v5['open'] if floor>=near['selected_floor']}
    cuts=[int(e) for e,d in near['results'].items() if d[0]!='open']
    five_live=sorted(subtract(set(five_live),cuts))
    assert len(five_live)==near['remaining']==329, (len(five_live),near['remaining'])
    pending['18,1']['v3=0']={'coordinate':'v5','open':five_live,'strict_tail':v5['strict_tail'],
                            'proof':'Continuation/E/H1FiveNear.py'}
    carrier,square=z['carrier'],z['square']
    assert carrier['exact_tail_t_return']==8 and square['exact_excluded_j']==list(range(13,18))
    pending['18,1']['return_bounds']={'anonymous_common_carrier':8,'ordinary_square_when_v3_zero':12,
                                     'proofs':['Continuation/E/H1CarrierTail.py','Continuation/E/H1DominantSquare.py']}
    a=z['a']
    assert a['scope']==[2,6] and a['status']=='OPEN'
    assert all(a[k] for k in ('cold_new','cold_parent_x12','cold_x26','cold_anchor22_x8','cold_anchor22_x10','cold_anchor22_x12'))
    closed_h6=[tuple(x) for x in a['new_original_exclusions']]
    assert set(map(tuple,a['original_remaining']))==subtract(h6,closed_h6)
    assert closed_h6==[(2,719850697,12),(2,719850697,26),(22,47,8),(22,47,10),(22,47,12)] and not a['x12_open']
    assert a['x12_closed']==[[2,6,2,719850697,12,e,2] for e in (1,2)]
    pending['2,6']={'anchor22_interior':[r for r in a['anchor22_interior'] if tuple(r['scope'][2:]) not in closed_h6],
                    'proof':'Continuation/A/Frontier.py'}
    f50=z['f50']
    assert (f50['f'],f50['h'],f50['closed'])==(12,50,True)
    assert f50['covered']==[[2,1],[2,2],[2,4],[2,5],[4],[6],[8]]
    closed_seconds.append((12,50))
    l54=1533581097468486062252155831669
    split54,low54,alt54=z['f54']
    assert split54=={'owner':l54,'spectrum':[1,2,4,5,6,8,9,10,12,13,14],'first_unaffordable':31}
    assert alt54=={'owner':39165545768153953831,'spectrum':list(range(2,23,2)),'first_unaffordable':47}
    refinements54=[low54,*z['f54_high']]
    assert all(r['scope'][:3]==[12,54,l54] and r['closed'] for r in refinements54)
    cuts54=sorted(r['scope'][-1] for r in refinements54)
    assert cuts54==[1,13,14]
    pending['12,54']={'coordinate':'forced_owner_exponent','owner':str(l54),
                        'open':sorted(subtract(set(split54['spectrum']),cuts54)),'closed':cuts54,
                        'proofs':['Continuation/F/H54.py','Continuation/F/H54High.py']}
    f64=z['f64']
    assert (f64['f'],f64['h'],f64['closed'])==(12,64,True)
    assert f64['covered']==[[2,2],[2,4],[4],[6],[8],[10]]
    closed_seconds.append((12,64))
    h70=z['h70']
    assert h70['scope']==[12,70] and h70['history_replayed'] and h70['closed']
    assert not h70['primary_remaining'] and h70['primary_closed']==[2,4,10,12]
    closed_seconds.append((12,70))
    h38=z['h38']
    assert h38['scope']==[12,38] and h38['status']=='OPEN' and h38['history_replayed']
    assert h38['closed_rows']==[45366] and len(h38['remaining'])==len(set(h38['remaining']))==21
    pending['12,38']={'coordinate':'frozen_tree_row','closed':h38['closed_rows'],'open':h38['remaining'],
                      'parent_sha256':h38['parent_sha256'],'proof':'Continuation/B/Cut38.py'}
    mid=z['mid']
    nxt=z['mid_next']
    assert mid['status']=='OPEN' and set(mid['cells'])=={'52','60'}
    assert nxt['scope']==[12,60] and not nxt['whole_closed']
    for h,data in mid['cells'].items():
        assert data['scope']==[12,int(h)] and data['owner']==854308671269 and not data['whole_closed']
        live=subtract(set(data['spectrum']),data['closed_heights'])
        assert sorted(live)==data['remaining']
        closed=data['closed_heights']
        if h=='60':
            live=subtract(live,nxt['closed_heights'])
            assert sorted(live)==nxt['remaining']
            closed=sorted(closed+nxt['closed_heights'])
        assert live
        pending[f'12,{h}']={'coordinate':'forced_owner_exponent','owner':'854308671269',
                             'open':sorted(live),'closed':closed,
                             'proof':'Continuation/B/Mid.py' if h=='52' else 'Continuation/B/MidNext.py'}
    c=z['c']
    assert c['key']==KEY and set(map(tuple,c['frontier_before']))=={(f,h) for f,h in seconds if f==18}
    f18_closed=[tuple(x) for x in c['closed_cells']]
    assert f18_closed==[(18,24),(18,26),(18,28)]
    assert c['frontier_after']==sorted(map(list,subtract({(f,h) for f,h in seconds if f==18},f18_closed))), c['frontier_after']
    h22=z['h22']
    assert h22['scope']==[18,22] and h22['closed'] and h22['closed_cells']==[[18,22]]
    assert h22['frontier_before']==c['frontier_before'] and [a['remaining'] for a in h22['axes']]==[[2],[2],[]]
    closed_seconds.extend([(18,22),*f18_closed])
    assert [(x['scope'],x['whole']) for x in c['fibers']]==[([18,18],False),([18,20],False),([18,24],True),([18,26],True),([18,28],True)]
    assert [x['remaining'] for x in c['fibers'] if not x['whole']]==[[2],[2,4,6,8]]
    for cell in (x for x in c['fibers'] if not x['whole']):
        f,h=cell['scope']
        pending[f'{f},{h}']={'coordinate':'forced_owner_exponent','owner':cell['owner'],
                            'open':cell['remaining'],'proof':'Continuation/C/Verify.py'}
    h18=z['h18']
    p18=pending['18,18']
    assert list(map(int,h18['scope']))==[18,18,int(p18['owner']),2] and p18['open']==[2]
    assert not h18['closed'] and h18['remaining']==[2,4,6,8]
    finer=z['h18_finer']
    assert finer['scope']==h18['scope'] and finer['owner']==h18['owner']
    assert [r['scope'] for r in finer['checks']]==[h18['scope']+[int(h18['owner']),8]] and all(r['closed'] for r in finer['checks'])
    finer_live=sorted(subtract(set(h18['remaining']),finer['exact_heights_excluded']))
    assert finer_live==[2,4,6]
    third=z['h18_third']
    assert third['scope']==h18['scope']+[int(h18['owner']),2] and 2 in finer_live
    assert not third['closed'] and third['tail']==19 and third['remaining']==[2]
    p18['owner=2']={'coordinate':'secondary_forced_owner_exponent','owner':h18['owner'],
                    'open':finer_live,'proof':'Continuation/C/H18Finer.py',
                    'owner=2':{'coordinate':'tertiary_forced_owner_exponent','owner':third['owner'],
                               'open':third['remaining'],'proof':'Continuation/C/H18Third.py'}}
    p20=pending['18,20']
    high,eight=z['h20_high'],z['h20_eight']
    owner20=int(p20['owner'])
    assert high['scope']==[18,20] and int(high['owner'])==owner20 and high['exact_heights_excluded']==[4,6]
    assert [(q['scope'],q['closed']) for q in high['cuts']]==[([18,20,owner20,e],True) for e in (4,6)]
    assert eight['scope']==[18,20,owner20,8] and eight['closed']
    assert sorted(subtract(set(p20['open']),[4,6,8]))==[2]
    p20.update(open=[2],closed=[4,6,8],proofs=['Continuation/C/Verify.py','Continuation/C/H20High.py','Continuation/C/H20Eight.py'])
    del p20['proof']
    seconds=subtract(seconds,closed_seconds)
    h6=subtract(h6,closed_h6)
    assert bool(h6)==((2,6) in seconds)
    assert len(seconds)==46-len(closed_seconds) and len(h6)==17-len(closed_h6)
    assert all(tuple(map(int,k.split(','))) in seconds for k in pending)
    remaining={str(f):sorted(h for i,h in seconds if i==f) for f in sorted({f for f,_ in seconds})}
    assert remaining, 'a full-key result requires a separate global acceptance audit'
    results=dict(schema='P19I00009Continuation1',base=BASE,shard=SHARD,key=KEY,status='OPEN',
                 whole_seconds_closed=list(map(list,closed_seconds)),whole_h6_triples_closed=list(map(list,closed_h6)),
                 full_keys_closed=0,shards_closed=0,
                 official=dict(closed=3042,open=30,keys=37,singletons=24,edges=40),
                 continuation_proofs={'h1':{'initial':len(h1['initial']),'remaining':len(rest_h1)}})
    frontier=dict(schema='P19I00009LocalFrontier1',base=BASE,shard=SHARD,key=KEY,status='OPEN',
                  official_source='Research/P19I00006/OpenFrontier.json',firsts_remaining=list(map(int,remaining)),
                  seconds_remaining=remaining, h6_triples_remaining=sorted(map(list,h6)), refined_cells=pending)
    return results,frontier


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cold-archive',action='store_true',help='also invoke the immediately previous published replay')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true',help='compare against the committed results and local frontier')
    mode.add_argument('--write',action='store_true',help='regenerate the two local summaries; not the official ledger')
    p.add_argument('--workers',type=int,default=1,choices=range(1,7),help='independent replay processes; coverage is unchanged')
    args=p.parse_args()
    sys.path.insert(0,str(HERE))
    import Increment,Next,Scoped,Tightened,Latest,Advance,Expand,Refinements,Progress,MidClosures,FurtherClosures,FinalNarrow,NarrowAgain,SealNext,CutAgain,FollowOn,ThinAgain,ResidualCuts,CloseMore,ScopeCuts,FinishSix,RefineLater,Deepen,FinishPairs
    import BindFactorAxes, CloseTwentyTwo
    results,frontier=replay(args.cold_archive,args.workers)
    results,frontier=Increment.apply(results,frontier,Increment.run_bundles(args.workers))
    results,frontier=Next.apply(results,frontier,Next.run_bundles(args.workers))
    results,frontier=Scoped.apply(results,frontier,Scoped.run_bundles(args.workers))
    results,frontier=Tightened.apply(results,frontier,Tightened.run_bundles(args.workers))
    results,frontier=Latest.apply(results,frontier,Latest.run_bundles(args.workers))
    results,frontier=Advance.apply(results,frontier,Advance.run_bundles(args.workers))
    results,frontier=Expand.apply(results,frontier,Expand.run_bundles(args.workers))
    results,frontier=Refinements.apply(results,frontier,Refinements.run_bundles(args.workers))
    results,frontier=Progress.apply(results,frontier,Progress.run_bundles(args.workers))
    results,frontier=MidClosures.apply(results,frontier,MidClosures.run_bundles(args.workers))
    results,frontier=FurtherClosures.apply(results,frontier,FurtherClosures.run_bundles(args.workers))
    results,frontier=FinalNarrow.apply(results,frontier,FinalNarrow.run_bundles(args.workers))
    results,frontier=NarrowAgain.apply(results,frontier,NarrowAgain.run_bundles(args.workers))
    results,frontier=SealNext.apply(results,frontier,SealNext.run_bundles(args.workers))
    results,frontier=CutAgain.apply(results,frontier,CutAgain.run_bundles(args.workers))
    results,frontier=FollowOn.apply(results,frontier,FollowOn.run_bundles(args.workers))
    results,frontier=ThinAgain.apply(results,frontier,ThinAgain.run_bundles(args.workers))
    results,frontier=ResidualCuts.apply(results,frontier,ResidualCuts.run_bundles(args.workers))
    results,frontier=CloseMore.apply(results,frontier,CloseMore.run_bundles(args.workers))
    results,frontier=ScopeCuts.apply(results,frontier,ScopeCuts.run_bundles(args.workers))
    results,frontier=FinishSix.apply(results,frontier,FinishSix.run_bundles(args.workers))
    results,frontier=RefineLater.apply(results,frontier,RefineLater.run_bundles(args.workers))
    results,frontier=Deepen.apply(results,frontier,Deepen.run_bundles(args.workers))
    results,frontier=FinishPairs.apply(results,frontier,FinishPairs.run_bundles(args.workers))
    results,frontier=CloseTwentyTwo.apply(results,frontier,CloseTwentyTwo.replay())
    results,frontier=BindFactorAxes.apply(results,frontier,BindFactorAxes.replay(args.workers))
    import H28EulerCut
    results,frontier=H28EulerCut.apply(results,frontier)
    import CloseTwentyEight
    results,frontier=CloseTwentyEight.apply(results,frontier)
    import CloseTwentySix
    results,frontier=CloseTwentySix.apply(results,frontier)
    import CloseSixtySix
    results,frontier=CloseSixtySix.apply(results,frontier)
    import CloseOriginalTwenty
    results,frontier=CloseOriginalTwenty.apply(results,frontier)
    import CloseTwelveEighteen
    results,frontier=CloseTwelveEighteen.apply(results,frontier)
    import CloseTwelveSixteen
    results,frontier=CloseTwelveSixteen.apply(results,frontier)
    import RefineLocalCells
    results,frontier=RefineLocalCells.apply(results,frontier)
    import OriginalCuts
    results,frontier=OriginalCuts.apply(results,frontier)
    import CloseOriginalSix
    results,frontier=CloseOriginalSix.apply(results,frontier)
    import RefineEulerAndUpper
    results,frontier=RefineEulerAndUpper.apply(results,frontier)
    import CloseTwelveFourteen
    results,frontier=CloseTwelveFourteen.apply(results,frontier)
    import OriginalSecondCut
    results,frontier=OriginalSecondCut.apply(results,frontier)
    import RefineFortyTwoEuler
    results,frontier=RefineFortyTwoEuler.apply(results,frontier)
    import RefineFixedEuler
    results,frontier=RefineFixedEuler.apply(results,frontier)
    import BindH42Lower
    results,frontier=BindH42Lower.apply(results,frontier)
    import BindH42Six
    results,frontier=BindH42Six.apply(results,frontier)
    # Reserve Research/*/OpenFrontier.json for the dashboard's global ledgers.
    for name,doc in [('Results.json',results),('LocalFrontier.json',frontier)]:
        dest=H/name
        if args.check:
            expected=json.loads(dest.read_bytes())
            actual=json_shape(doc)
            mismatch=sorted(k for k in expected.keys()|actual.keys() if expected.get(k)!=actual.get(k))
            assert expected==actual, (name,mismatch)
        if args.write:dest.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n',encoding='ascii')
    print(json.dumps(dict(results=results,frontier=frontier),sort_keys=True))


if __name__=='__main__':
    main()
