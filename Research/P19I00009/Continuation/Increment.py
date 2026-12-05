"""Independent exact set differences for the post-r5 scope additions."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command, subtract


def run_bundles(workers):
    base={'a4':('A/Frontier.py',('--cold-anchor22-x4',),False),
          'a6':('A/Frontier.py',('--cold-anchor22-x6',),False),
          'b58':('B/Cut58.py',('--check',),True),
          'b58x':('B/Cut58Next.py',('--check',),True),
          'c1012':('C/H1012Small.py',('--check',),False),
          'c1012x':('C/H1012Extra.py',('--check',),False),
          'c1416':('C/H1416.py',('--check',),False),
          'c14x':('C/H14Square.py',('--check',),False),
          'c16x':('C/H16Euler.py',('--check',),False),
          'c20x':('C/H20Square.py',('--check',),False),
          'v48':('E/H1Positive48.py',('--cold-parent','--check'),False),
          'v48x':('Lead/H1Budget48.py',(),False),
          'v48a':('Lead/H1Budget48.py',(12,16,'--abundance'),False),
          'v48b':('Lead/H1Budget48.py',(6,'--cutoff',1103,'--abundance'),False)}

    def replay(job):
        p,args,lines=job
        data=command(HERE/p,*args,lines=lines)
        return data[-1] if lines else data

    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(base,ex.map(replay,base.values())))


def apply(results, frontier, z):
    assert __debug__ and results['key']==frontier['key']==[19,30]
    assert results['status']==frontier['status']=='OPEN'

    def sec(f,h):
        assert h in frontier['seconds_remaining'][str(f)]
        return f'{f},{h}'

    pending=frontier['refined_cells']
    old=set(map(tuple,frontier['h6_triples_remaining']))
    closed=set(map(tuple,results['whole_h6_triples_closed']))
    assert len(old)==12 and len(closed)==5 and not (old&closed)
    extra=[]
    for h in (4,6):
        r=z[f'a{h}']
        assert r['scope']==[2,6] and r['status']=='OPEN' and r[f'cold_anchor22_x{h}']
        assert r['new_original_exclusions']==[[22,47,h]]
        assert set(map(tuple,r['original_remaining']))==subtract(old|closed,[(22,47,h)])
        extra.append((22,47,h))
    frontier['h6_triples_remaining']=sorted(map(list,subtract(old,extra)))
    results['whole_h6_triples_closed']=sorted(map(list,closed.union(extra)))
    a2=pending[sec(2,6)]
    a2['anchor22_interior']=[r for r in a2['anchor22_interior'] if tuple(r['scope'][2:]) not in extra]

    b,x=z['b58'],z['b58x']
    assert b['scope']==x['scope']==[12,58] and b['owner']==x['owner']==854308671269
    assert not b['whole_closed'] and not x['whole_closed']
    first=subtract(set(b['spectrum']),b['closed_heights'])
    second=subtract(first,x['closed_heights'])
    assert sorted(first)==b['remaining'] and sorted(second)==x['remaining'] and len(second)==14
    pending[sec(12,58)]={'coordinate':'forced_owner_exponent','owner':str(b['owner']),
                        'open':sorted(second),'closed':sorted(b['closed_heights']+x['closed_heights']),
                        'proofs':['Continuation/B/Cut58.py','Continuation/B/Cut58Next.py']}

    for b,x,h,want in zip(z['c1012']['fibers'],z['c1012x']['fibers'],(10,12),([1,2,4,6],[2,4,6,8,10,12]),strict=True):
        assert b['scope']==x['scope']==[18,h] and b['owner']==x['owner']
        for r in (b,x):
            assert all(t['scope'][:3]==[18,h,int(b['owner'])] for t in r['cuts'])
            assert r['exact_heights_excluded']==[t['scope'][-1] for t in r['cuts'] if t['closed']]
        cuts=b['exact_heights_excluded']+x['exact_heights_excluded']
        assert sorted(subtract(set(b['axis']),cuts))==want
        pending[sec(18,h)]={'coordinate':'forced_owner_exponent','owner':b['owner'],'open':want,
                            'closed':sorted(cuts),'proofs':['Continuation/C/H1012Small.py','Continuation/C/H1012Extra.py']}

    assert not z['c1416']['closed_cells']
    h14,h16=z['c1416']['fibers']
    assert h14['scope']==[18,14] and h16['scope']==[18,16]
    assert h14['remaining']==[2] and h16['remaining']==[1,2]
    d14,d16=z['c14x'],z['c16x']
    assert d14['scope']==[18,14,int(h14['owner']),2] and d14['remaining']==[2] and not d14['closed']
    assert d16['scope']==[18,16,int(h16['owner']),1] and d16['closed']
    pending[sec(18,14)]={'coordinate':'forced_owner_exponent','owner':h14['owner'],'open':h14['remaining'],
                        'proof':'Continuation/C/H1416.py','owner=2':{'coordinate':'secondary_forced_owner_exponent',
                        'owner':d14['owner'],'open':d14['remaining'],'proof':'Continuation/C/H14Square.py'}}
    pending[sec(18,16)]={'coordinate':'forced_owner_exponent','owner':h16['owner'],'open':[2],
                        'proofs':['Continuation/C/H1416.py','Continuation/C/H16Euler.py']}
    d20=z['c20x']; p20=pending[sec(18,20)]
    assert p20['open']==[2] and d20['scope']==[18,20,int(p20['owner']),2]
    assert d20['remaining']==[2] and not d20['closed']
    p20['owner=2']={'coordinate':'secondary_forced_owner_exponent','owner':d20['owner'],
                    'open':d20['remaining'],'proof':'Continuation/C/H20Square.py'}

    h1=pending[sec(18,1)]; e,s,a,b=(z[k] for k in ('v48','v48x','v48a','v48b'))
    assert 48 in h1['open'] and e['scope']==s['scope']==a['scope']==b['scope']==[18,1,48]
    rest={r['v5'] for r in e['results'] if not r['closed']}
    assert rest=={6,10,12,16}
    changed=[r for source in (s,a,b) for r in source['results']]
    labels=[r['v5'] for r in changed]
    assert labels==[10,12,16,6] and all(r['closed'] for r in changed)
    assert not subtract(rest,labels)
    h1['open']=sorted(subtract(set(h1['open']),[48]))
    h1['proofs']+=['Continuation/E/H1Positive48.py','Continuation/Lead/H1Budget48.py']
    results['continuation_proofs']['h1']['remaining']=len(h1['open'])
    return results,frontier


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,choices=range(1,7),default=4)
    p.add_argument('--out',type=Path,required=True,help='separate output file; does not update committed summaries')
    p.add_argument('--bundles-only',action='store_true',help='emit raw cold scopes for an in-session smoke test')
    a=p.parse_args()
    cold=run_bundles(a.workers)
    if a.bundles_only:
        z=cold
    else:
        r,f=(json.loads((HERE.parent/n).read_bytes()) for n in ('Results.json','LocalFrontier.json'))
        z=apply(r,f,cold)
    a.out.write_text(json.dumps(z,sort_keys=True,indent=2)+'\n',encoding='utf-8')
