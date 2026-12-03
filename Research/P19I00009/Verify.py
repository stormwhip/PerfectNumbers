"""Offline P19_I00009 checkpoint replay. It returns OPEN for a nonempty proof frontier."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import subprocess
import sys

H=Path(__file__).resolve().parent
R=H.parent/'Dec04Frontier2400'
BASE='52f4c867ea2f031a85ccdab2b93a0feec6c8c0b0'


def run(script,*args,show=True):
    if show:print('RUN',script.name,*args,file=sys.stderr,flush=True)
    r=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(script),*map(str,args)],
                     check=True,text=True,stdout=subprocess.PIPE)
    return r.stdout


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cold-baseline',action='store_true',help='recompute original h6 stock cover and historical first arithmetic (long)')
    p.add_argument('--cold-h48',action='store_true',help='recompute h48 side-cover (Linux/WSL g++ and GMP)')
    p.add_argument('--coverage',type=Path,help='optional JSON destination for the recomputed frontier')
    a=p.parse_args();assert __debug__
    sys.path.insert(0,str(H/'G'))
    import Rebuild as G
    second=G.seconds(G.registry()); baseline=json.loads((H/'G/SecondBaseline.json').read_bytes())
    assert json.loads(json.dumps(second,sort_keys=True))==baseline
    historical=json.loads((H/'BaselineH6.json').read_bytes())
    triples={tuple(v) for v in historical['h6_triples']}
    if a.cold_baseline:
        historical_firsts=run(R/'Root1930/Replay.py','--verify-historical-firsts')
        assert json.loads(historical_firsts.splitlines()[-1])['first_domain']==second['first_domain']
        old,_=G.h6_original()
        union=json.loads(run(R/'PairedAudit/UnionH6.py',2).splitlines()[-1])
        # The separate recursive attachment closes (16,p,2); it is NOT in the old union.
        closed=json.loads(run(R/'Root1930/Paired/RecursiveBans.py','KGe16x2').splitlines()[-1])
        assert closed['row']=='KGe16x2' and closed['closed']
        assert set(G.h6_union(old,union))==triples
    anchors={int(k):set(v) for k,v in historical['v137_open'].items()}
    if a.cold_baseline:
        # This independent verifier asserts these exact lists and checks the six grafts.
        run(H/'G/Anchor137.py')
    new=[]
    raw=run(H/'A/Replay.py').splitlines()
    replay=[json.loads(s) for s in raw[:-1]]
    assert sorted(r['case'] for r in replay)==json.loads(raw[-1])['closed_cells_or_137_children']
    import re
    for payload in replay:
        m=re.fullmatch(r'KGe(\d+)x(\d+)(?:I(\d+))?',payload['case']);assert m
        anchor,b=map(int,m.groups()[:2]);i=m[3]
        pivot={2:719850697,16:187304926621,22:47}[anchor]
        t=(anchor,pivot,b)
        assert t in triples and payload['open']==0
        if i is None:
            triples.remove(t);coords=[2,6,anchor,b]
            if anchor==16:anchors[b].clear()
        else:
            i=int(i);assert anchor==16 and i in anchors[b]
            anchors[b].remove(i);coords=[2,6,anchor,b,i]
            if not anchors[b]:triples.remove(t)
        new.append({**payload,'scope':coords})
    fort=json.loads(run(H/'F/Slice40.py'))
    assert fort['scope']==[2,6,16,187304926621,16,137,40] and fort['closed']
    if 40 in anchors[16]:
        anchors[16].remove(40)
        if not anchors[16]:triples.remove((16,187304926621,16))
    new.append({'scope':[2,6,16,16,40], 'verifier':'F/Slice40.py',
                'strict_integer_floor10':fort['independent_floor10'],'open':0})
    for b in (16,18):
        ten=json.loads(run(H/'F/Slice10.py','--pivot-height',b))
        assert ten['scope']==[2,6,16,b,10] and ten['proven_children']==1
        assert 10 in anchors[b]
        anchors[b].remove(10)
        if not anchors[b]:triples.remove((16,187304926621,b))
        new.append({'scope':ten['scope'],'open':0,'verifier':'F/Slice10.py'})
    if not triples:second['seconds'][2].remove(6)
    h48=json.loads((H/'C/Exterior48FiniteReceipt.json').read_bytes())
    h48_base=json.loads((H/'D/Exterior48ExtraOwner.json').read_bytes())
    ext={(j,v) for j,v,*_ in h48_base['windows']}
    cut=set(map(tuple,h48['kernel']['exclusions'])); left=set(map(tuple,h48['kernel']['residual']))
    assert len(ext)==h48_base['remaining'] and cut<=ext and left==ext-cut and len(left)==h48['kernel']['remaining']
    if a.cold_h48:
        run(H/'C/Linear.py','--check',48)
        assert json.loads(run(H/'C/Exterior48Finite.py','--extra-owner','--max-width',h48['max_width']))==h48['kernel']
    secs={f:hs for f,hs in second['seconds'].items() if hs}
    assert secs, 'closed-frontier acceptance requires final global ledger audit'
    coverage={'schema':'P19I00009Coverage1','base':BASE,'status':'OPEN','key':[19,30],
              'first_domain':second['first_domain'],'firsts_remaining':sorted(secs),'seconds_remaining':secs,
              'h6_triples_remaining':sorted(triples),'h6_anchor16_v137_remaining':{b:sorted(v) for b,v in anchors.items()},
              'new_exact_grafts':new,'cold_baseline':a.cold_baseline,
              'f18_h48':{'exterior_linear_pairs_remaining':h48['kernel']['remaining'],
                         'cold_replayed':a.cold_h48,'receipt':'C/Exterior48FiniteReceipt.json'}}
    out=json.dumps(coverage,sort_keys=True,indent=2)+'\n'
    if a.coverage:a.coverage.write_text(out,encoding='ascii')
    print(out,end='')

if __name__=='__main__':main()
