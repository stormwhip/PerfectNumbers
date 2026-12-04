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
    if sys.argv[1:2]==['--continuation']:
        return subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                              str(H/'Continuation/Verify.py'),*sys.argv[2:]],check=True)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cold-baseline',action='store_true',help='replay inherited h6 stock coverage and historical firsts (long; see separate historical checks in G/Report.md)')
    p.add_argument('--cold-h48',action='store_true',help='recompute h48 side-cover (Linux/WSL g++ and GMP)')
    p.add_argument('--coverage',type=Path,help='optional JSON destination for the recomputed frontier')
    a=p.parse_args();assert __debug__
    sys.path.insert(0,str(H/'G'))
    import Rebuild as G
    second=G.seconds(G.registry()); baseline=json.loads((H/'G/SecondBaseline.json').read_bytes())
    assert json.loads(json.dumps(second,sort_keys=True))==baseline
    historical=json.loads((H/'BaselineH6.json').read_bytes())
    historic_audit=json.loads((H/'G/H6Baseline.json').read_bytes())
    assert historical['h6_triples']==historic_audit['h6_triples']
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
        anchor_cold=json.loads(run(H/'G/Anchor137.py'))['by_secondary_height']
        assert {b:r['remaining'] for b,r in anchor_cold.items()}==historical['v137_open']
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
    six=json.loads(run(H/'D/ExteriorH6.py','--no-parity'))
    assert six['scope']==[2,6,16,187304926621,16,137,6] and six['closed'] and not six['surv']
    assert len(six['order_excluded'])==2 and anchors[16]=={6}
    anchors[16].remove(6);triples.remove((16,187304926621,16))
    new.append({'scope':[2,6,16,16,6],'open':0,'verifier':'D/ExteriorH6.py --no-parity',
                'order_exclusions':len(six['order_excluded']),'exterior_windows_examined':six['remaining']})
    for i,old_matches in [(4,794),(6,636)]:
        h18=json.loads(run(H/'D/ExteriorH6.py','--ph',18,'--i',i,'--windows'))
        assert h18==json.loads((H/f'D/ExteriorH18I{i}Receipt.json').read_bytes())
        assert h18['scope']==[2,6,16,187304926621,18,137,i] and h18['closed']
        assert h18['old']==old_matches and h18['remaining']==h18['internals']==0 and i in anchors[18]
        anchors[18].remove(i)
        if not anchors[18]:triples.remove((16,187304926621,18))
        new.append({'scope':[2,6,16,18,i],'open':0,'verifier':'D/ExteriorH6.py --ph 18',
                    'exterior_windows_eliminated':old_matches})
    h22=json.loads(run(H/'A/Hybrid22.py'))
    t22=tuple(h22['whole_original_triple']);assert t22==(22,47,16) and h22['closed'] and t22 in triples
    triples.remove(t22)
    new.append({'scope':[2,6,22,16],'open':0,'verifier':'A/Hybrid22.py'})
    for height in (40,42):
        opts=['--check'] if height==40 else ['--x42','--check']
        ah=json.loads(run(H/'A/Anchor2X40CRT.py',*opts))
        th=tuple(ah['scope']); assert th==(2,719850697,height) and th in triples and ah['closed']
        assert all(not (r['unresolved'] or r['open'] or r['guarded']) for r in ah['reports'])
        triples.remove(th)
        new.append({'scope':[2,6,2,height],'open':0,'verifier':'A/Anchor2X40CRT.py '+' '.join(opts),
                    'lifted_classes':sum(r['classes'] for r in ah['reports'])})
    if not triples:second['seconds'][2].remove(6)
    h48=json.loads((H/'C/Exterior48FiniteReceipt.json').read_bytes())
    h48_base=json.loads((H/'D/Exterior48ExtraOwner.json').read_bytes())
    ext={(j,v) for j,v,*_ in h48_base['windows']}
    cut=set(map(tuple,h48['kernel']['exclusions'])); left=set(map(tuple,h48['kernel']['residual']))
    assert len(ext)==h48_base['remaining'] and cut<=ext and left==ext-cut and len(left)==h48['kernel']['remaining']
    reserve=json.loads((H/'C/Exterior48ReserveReceipt.json').read_bytes())['with_parity']
    short=json.loads((H/'C/Exterior48ReserveFiniteReceipt.json').read_bytes())
    kept={(j,v) for j,v,*_ in reserve['windows']}; narrow=set(map(tuple,short['residual']))
    assert kept<=left and len(kept)==short['prior']==reserve['remaining']
    short_dead=set(map(tuple,short['exclusions']))
    assert short_dead<=kept and kept-short_dead==narrow and len(narrow)==short['remaining']
    outer={(j,v):(int(lo),int(hi)) for j,v,lo,hi in reserve['windows']}
    for receipt in ('Exterior48CycloReserveReceipt.json','Exterior48Cyclo10BReceipt.json'):
        windows=json.loads((H/'C'/receipt).read_bytes())['windows']
        assert len(windows)==len(narrow) and {(j,v) for j,v,*_ in windows}==narrow
        assert all(outer[j,v][0]<=int(lo)<=int(hi)<=outer[j,v][1] for j,v,lo,hi in windows)
    cyclo_path=H/'C/Exterior48CycloFiniteReceipt.json'
    cyclo=json.loads(cyclo_path.read_bytes()); cyclo_dead=set(map(tuple,cyclo['exclusions']))
    assert cyclo['prior']==len(narrow) and cyclo_dead<=narrow
    narrow-=cyclo_dead
    assert narrow==set(map(tuple,cyclo['residual']))
    selected_path=H/'C/Exterior48SelectedReceipt.json'
    selected=json.loads(selected_path.read_bytes());selected_dead=set(map(tuple,selected['exclusions']))
    assert selected['prior']==short['remaining'] and selected_dead<=narrow
    assert narrow-selected_dead==set(map(tuple,selected['residual']))-cyclo_dead
    narrow-=selected_dead
    medium_path=H/'C/Exterior48ReserveFinite22M.json'
    medium=json.loads(medium_path.read_bytes());medium_dead=set(map(tuple,medium['exclusions']))
    assert medium_dead<=narrow and medium['prior']==len(kept)
    assert set(map(tuple,medium['residual']))==kept-medium_dead
    narrow-=medium_dead
    if a.cold_h48:
        assert json.loads(run(H/'C/Exterior48Finite.py','--extra-owner','--max-width',h48['max_width']))==h48['kernel']
        run(H/'C/Exterior48ReserveFinite.py','--compare',H/'C/Exterior48ReserveFiniteReceipt.json')
        run(H/'C/Exterior48CycloFinite.py','6:34','9:9','--compare',cyclo_path)
        run(H/'C/Exterior48Selected.py','5:42','8:17','--check-parity','--compare',selected_path)
        run(H/'C/Exterior48ReserveFinite.py','--min-width',2000001,'--max-width',22000000,'--compare',medium_path)
    assert narrow and 48 in second['seconds'][18]
    proof=json.loads(run(H/'C/Close48.py','--check'))
    assert proof['scope']==[18,48] and proof['closed'] and proof['reduction'][-1]==0
    assert kept<={tuple(s['scope']) for s in proof['checked']}
    if a.cold_h48:
        rec=json.loads(run(H/'C/Emitter48Reciprocal.py','--check'))
        assert len(rec)==len(narrow) and {tuple(s['cell']) for s in rec}==narrow
        assert all(s['counters'][0]==s['counters'][1]>0 and not any(s['counters'][2:])
                   and not(s['remaining_shapes'] or s['witness'] or s['mask']) for s in rec)
    second['seconds'][18].remove(48)
    new.append({'scope':[18,48],'open':0,'verifier':'C/Close48.py --check',
                'independent':'C/Emitter48Reciprocal.py --check','exterior_windows_eliminated':proof['reduction'][-2],
                'direct_crt_classes':proof['lifted_classes']})
    assert 78 in second['seconds'][12]
    h78=json.loads(run(H/'Close78.py'))
    assert h78['scope']==[12,78] and h78['status']=='PROVED' and h78['open_prefixes']==[]
    assert h78['height_certificates']==[2,4,6,8,10]
    second['seconds'][12].remove(78)
    new.append({'scope':[12,78],'open':0,'verifier':'Close78.py','exact_owner_heights_closed':h78['height_certificates'],
                'lifted_classes_by_height':h78['lifted_classes_by_height']})
    assert 32 in second['seconds'][18]
    h32=json.loads(run(H/'H32Topup.py','--check'))
    assert h32['scope']==[18,32] and h32['closed'] and h32['open']==[]
    second['seconds'][18].remove(32)
    new.append({'scope':[18,32],'open':0,'verifier':'H32Topup.py --check',
                'merged_returns':h32['merged_returns'],'direct_crt_classes':h32['classes']})
    assert 34 in second['seconds'][18]
    h34=json.loads(run(H/'C/H34Closure.py'))
    assert h34['cell']==[18,34] and h34['closed'] and h34['unnamed_interior']==0
    second['seconds'][18].remove(34)
    new.append({'scope':[18,34],'open':0,'verifier':'C/H34Closure.py',
                'exterior_multipliers':h34['exterior_multipliers'],'order_paths':h34['order_paths']})
    assert 13 in second['seconds'][18]
    h13=json.loads(run(H/'C/H13Split.py','--check'))
    assert h13['cell']==[18,13] and h13['closed'] and [b[0] for b in h13['branches']]==[2,4]
    assert all(z[-1] for z in h13['branches'])
    second['seconds'][18].remove(13)
    new.append({'scope':[18,13],'open':0,'verifier':'C/H13Split.py --check',
                'split_owner':h13['split'],'exact_owner_heights_closed':[2,4]})
    assert 9 in second['seconds'][18]
    h9=json.loads(run(H/'H9Closure.py','--check'))
    assert h9['scope']==[18,9] and h9['closed'] and h9['open']==[] and h9['heights']==[4,6,10]
    second['seconds'][18].remove(9)
    new.append({'scope':[18,9],'open':0,'verifier':'H9Closure.py --check',
                'split_owner':h9['owner'],'exact_owner_heights_closed':h9['heights']})
    assert 72 in second['seconds'][12]
    h72=json.loads(run(H/'B/Close72.py').splitlines()[-1])
    assert [h72['f'],h72['h']]==[12,72] and h72['closed'] is True
    assert h72['primary_owner']==854308671269 and h72['secondary_owner']==40043070799
    assert h72['secondary_spectrum']==list(range(2,33,2))
    second['seconds'][12].remove(72)
    new.append({'scope':[12,72],'open':0,'verifier':'B/Close72.py',
                'primary_owner':h72['primary_owner'],'primary_spectrum':h72['primary_spectrum'],
                'secondary_owner':h72['secondary_owner'],'secondary_spectrum':h72['secondary_spectrum'],
                'independent':'B/H72V2Child2Phi13Square.py --check'})
    secs={f:hs for f,hs in second['seconds'].items() if hs}
    assert secs, 'closed-frontier acceptance requires final global ledger audit'
    coverage={'schema':'P19I00009Coverage1','base':BASE,'status':'OPEN','key':[19,30],
              'first_domain':second['first_domain'],'firsts_remaining':sorted(secs),'seconds_remaining':secs,
              'h6_triples_remaining':sorted(triples),'h6_anchor16_v137_remaining':{b:sorted(v) for b,v in anchors.items()},
              'new_exact_grafts':new,'cold_baseline':a.cold_baseline,
              'f18_h48':{'closed':True,'exterior_linear_pairs_remaining':0,
                          'remaining_coordinates':[],'last_six_closed':sorted(narrow),
                         'cold_replayed':a.cold_h48,
                          'compact_receipt':'C/Close48Receipt.json',
                          'receipts':[p.relative_to(H).as_posix() for p in (cyclo_path,selected_path,medium_path)]}}
    out=json.dumps(coverage,sort_keys=True,indent=2)+'\n'
    if a.coverage:a.coverage.write_text(out,encoding='ascii')
    print(out,end='')

if __name__=='__main__':main()
