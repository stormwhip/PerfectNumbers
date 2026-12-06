"""Cold, offline verifier of the typed December 6 (19,30) frontier overlay."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

HERE = Path(__file__).resolve().parent
H = HERE.parent
ROOT = H.parents[1]
C = H / 'Continuation'
A = C / 'A'
LEAD = C / 'Lead'
CG = H.parent / 'CounterexampleGuidedTheoremDiscovery'
BASE = 'c3e19378929d6a9ab5489eaa8a666b418d4dbfde'
TRIPLES = [[2,719850697,2], [2,719850697,4], [22,47,2]]
X2 = [2,6,*TRIPLES[0]]
P = 9163816273
FLAGS = ['-I', '-S', '-B', '-X', 'int_max_str_digits=0']
sys.path.insert(0, str(C))
from RemainingObligations import paths, price_task


def canonical(name):
    p = (H / name).resolve()
    raw = p.read_bytes().replace(b'\r\n', b'\n')
    ref = f'{BASE}:{p.relative_to(ROOT).as_posix()}'
    assert raw == subprocess.check_output(['git', 'show', ref], cwd=ROOT), name
    return json.loads(raw)


def command(p, *args, site=False, last=False):
    start = perf_counter()
    flags = [x for x in FLAGS if x != '-S' or not site]
    z = subprocess.run([sys.executable, *flags, str(p), *map(str,args)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if z.returncode:
        raise RuntimeError(f'{p.name} exited {z.returncode}:\n{z.stderr[-6000:]}')
    data = z.stdout.splitlines()[-1] if last else z.stdout
    seconds = round(perf_counter()-start, 3)
    print(f'{p.name} {" ".join(map(str,args))}: {seconds:.3f}s', file=sys.stderr, flush=True)
    return json.loads(data), seconds


def cover(n, scope):
    assert n['scope'] == scope and n['closed'] is True
    if 'split' in n:
        a = n['split']
        assert sorted(set(a['spectrum'])) == a['spectrum']
        assert all(e < a['first_unaffordable'] for e in a['spectrum'])
        assert len(a['spectrum']) == len(n['leaves'])
        for e,k in zip(a['spectrum'], n['leaves']):
            cover(k, scope+[a['owner'],e])


def subtract(old, gone):
    old, g = set(old), set(gone)
    assert len(g) == len(gone) and g <= old
    return sorted(old-g)


class Complement:
    def __init__(self, scopes):
        self.scopes = set(map(tuple, scopes))
        assert len(self.scopes) == len(scopes)
        self.changes = []

    def replace(self, root, out, proof):
        rt = tuple(root)
        selected = sorted(s for s in self.scopes if s[:len(rt)] == rt)
        assert selected, (root,proof)
        new = list(map(tuple, out))
        assert len(new) == len(set(new))
        assert all(s[:len(rt)] == rt for s in new)
        assert all(any(s[:len(p)] == p for p in selected) for s in new)
        self.scopes.difference_update(selected)
        assert self.scopes.isdisjoint(new)
        self.scopes.update(new)
        ordered = sorted(self.scopes)
        assert all(b[:len(a)] != a for a,b in zip(ordered,ordered[1:]))
        self.changes.append(dict(scope=root, proof=proof, input_count=len(selected), output_count=len(new)))

    def cut(self, scope, proof):
        assert tuple(scope) in self.scopes, (scope,proof)
        self.replace(scope, [], proof)


def tree_paths(n, s):
    assert not set(n['closed']) & set(n['open'])
    p = int(n['owner'])
    for e in n['open']:
        q = s+[p,e]
        if f'owner={e}' in n:
            yield from tree_paths(n[f'owner={e}'], q)
        else:
            yield q


def bind_x28(d, doc, proof, z):
    t = [2,719850697,28]
    s = [2,6,*t]
    old = doc['refined_cells']['2,6']['nested']['scopes'][','.join(map(str,t))]
    ax, = old['partitions']
    assert z['scope'] == ax['scope'] == s and z['owner'] == ax['owner']
    assert z['new_closed'] == ax['open'] == old['remaining'] and z['old_closed'] == ax['closed']
    assert z['square_leaves'] == 115 and z['closed'] and not z['remaining'] and z['new_original_exclusions'] == [t]
    d.replace(s, [], proof)
    c = canonical('Continuation/Original28Checkpoint.json')
    assert c['status'] == 'OPEN' and c['key'] == doc['key'] and c['shard'] == doc['shard']
    assert c['closed'] == t and c['remaining_cells'] == doc['seconds_remaining']
    assert c['remaining_original_triples'] == TRIPLES
    assert set(map(tuple,doc['h6_triples_remaining'])) == set(map(tuple,[t,*TRIPLES]))


def bind_x2(d, doc, a, b, e, independent, forest):
    src, = doc['refined_cells']['2,6']['nested']['scopes']['2,719850697,2']['partitions']
    for v,n in [(a,'R6X2CertificateReceipt'),(b,'R6X2DecicReceipt')]:
        assert v == canonical(f'Continuation/A/{n}.json')
        assert v['scope'] == X2 and v['owner'] == P
    assert src['scope'] == X2 and src['owner'] == P and a['tail'] == src['tail'] == 132
    assert a['domain'] == src['live'] and a['previously_closed'] == src['closed'] and a['prior_open'] == src['open']
    assert sorted(v['scope'][-1] for v in a['trees']) == a['excluded']
    for v in a['trees']:
        cover(v, X2+[P,v['scope'][-1]])
    assert a['remaining'] == b['previous'] == subtract(src['open'],a['excluded'])
    assert b['excluded'] == [10] and b['remaining'] == subtract(b['previous'],b['excluded'])
    cover(b['tree'],X2+[P,10])
    for hs,n in [(a['excluded'],'R6X2Certificate'),(b['excluded'],'R6X2Decic')]:
        for v in hs:
            d.cut(X2+[P,v], 'Continuation/A/'+n+'.py')
    # This covers the *whole* v_P=1 branch, including the Q≥6 monotone tail.
    assert e['scope'] == X2+[P,1,111753857,2]
    assert e['p_height_1_closed'] is True and e['q_height_2_closed'] is True
    receipt = json.loads((CG/'Round3/X2ReturnReceipt.json').read_bytes())
    assert e == {k:v for k,v in receipt.items() if k!='branches'}
    assert independent['exact_P1_branch'] is True and independent['source_count'] == len(receipt['branches']) == 9
    d.cut(X2+[P,1], 'CGTD/Round3/X2Return.py + IndependentX2.py')
    # The six strict forest covers and the earlier Euler proof are disjoint.
    assert forest['scope'] == X2 and forest['owner'] == P
    assert forest['heights'] == subtract(b['remaining'],[1])
    assert forest['uncovered'] == subtract(src['open'],forest['heights'])
    assert all(z['closed'] is True for z in forest['forest_proofs'])
    for e in forest['heights']:
        d.cut(X2+[P,e], 'Dec06/X2Complete.py')
    assert not any(s[:5] == tuple(X2) for s in d.scopes)


def ledger_info(z):
    f = canonical('../P19I00006/OpenFrontier.json')
    census = ['TotalShards','ClosedShards','OpenShards','DistinctKeys','SingletonShards','ShardKeyEdges']
    assert z['census'] == [f[k] for k in census] and z['shard_remaining'] == [[19,30]]
    by_shard = f['ShardRemainders']
    by_key = {}
    for shard, ks in by_shard.items():
        assert ks and len(ks) == len(set(map(tuple,ks)))
        for p,e in ks:
            by_key.setdefault(f'{p},{e}',[]).append(shard)
    assert {k:sorted(v) for k,v in by_key.items()} == f['KeyToShards']
    touched = by_key['19,30']
    assert touched == ['P19_I00009'] and by_shard[touched[0]] == [[19,30]]
    updated = {s:[k for k in ks if k != [19,30]] for s,ks in by_shard.items()}
    nonempty = [ks for ks in updated.values() if ks]
    hypothetical = [f['TotalShards'],f['TotalShards']-len(nonempty),len(nonempty),
                    len({tuple(k) for ks in nonempty for k in ks}),
                    sum(len(ks)==1 for ks in nonempty),sum(map(len,nonempty))]
    return dict(current=dict(zip(census,z['census'])), changes_applied=[],
                incidence=[dict(shard=s, before=by_shard[s], after_if_proved=updated[s]) for s in touched],
                census_if_proved=dict(zip(census,hypothetical)))


def main(args):
    assert __debug__
    f = canonical('LocalFrontier.json')
    o = canonical('RemainingObligations.json')
    initial = list(paths(f))
    assert o['rows'] == [price_task(s) for s in initial]
    d = Complement(initial)
    jobs = dict(
        x28=(A/'R6Original28.py',),
        x2=(A/'R6X2Certificate.py',), decic=(A/'R6X2Decic.py',),
        x2e=(CG/'Round3/X2Return.py','--check'),
        x2e_ind=(CG/'Round3/IndependentX2.py',),
        x2forest=(HERE/'X2Complete.py',),
        h40=(CG/'Round2/Audit8543.py',),
        h42=(HERE/'F12/H42Replay.py','--workers',min(6,args.workers)),
        h12=(HERE/'F12/PlaneForest.py',),
        ledger=(H/'ShardBaseline.py',),
        fixed1012=(LEAD/'R6FixedEuler.py',10,12),
        fixed6=(HERE/'FixedSix.py',),
        fivetail=(HERE/'FiveTail.py',6,12,16,'--cutoffs',4001),
        f18forest=(HERE/'F18Forest.py',),
        **{f'price{h}':(HERE/'PositivePrice.py',h) for h in (6,12,16)},
        **{f'high{h}':(HERE/'PositivePrice.py',h,'--high') for h in (6,12,16)},
        **{f'four{h}':(HERE/'FourPrice.py',h) for h in (6,12,16)},
        anchor=(HERE/'A22/VerifyDelta.py','--scope','anchor','--predecessor-cold'),
        x4=(HERE/'A22/VerifyDelta.py','--scope','x4','--predecessor-cold'),
    )
    # Start the long arithmetic and anchor replays first; all jobs are offline and disjoint.
    priority = ('fixed6','four12','anchor','four6','four16','h12','f18forest','x28','h42','fixed1012','x4')
    order = dict.fromkeys((*priority,*jobs))
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        result = {k:ex.submit(command,*jobs[k],site=k.startswith('fixed'),last=k.startswith('fixed'))
                  for k in order}
        timing = {}
        def get(k):
            z,timing[k] = result[k].result()
            return z
        bind_x28(d,f,'Continuation/BindOriginalTwentyEight.py',get('x28'))
        bind_x2(d,f,*(get(k) for k in ('x2','decic','x2e','x2e_ind','x2forest')))
        h40 = get('h40')
        assert h40['scope'] == [12,40,854308671269,13] and h40['excluded'] is True
        assert h40['remaining_heights'] == subtract(f['refined_cells']['12,40']['open'],[13])
        d.cut(h40['scope'],'CGTD/Round2/Audit8543.py')
        h42 = get('h42')
        assert h42['key'] == [19,30] and h42['scope'] == [12,42]
        h42_paths = list(tree_paths(h42['axis'],[12,42]))
        assert h42_paths == h42['live_scopes'] and h42['whole_closed'] == (not h42_paths)
        d.replace([12,42], h42_paths, 'Dec06/F12/H42Replay.py')
        h12=get('h12')
        assert h12['key']==[19,30] and h12['scope']==[12]
        assert set(map(tuple,h12['initial']))=={s for s in d.scopes if s[0]==12 and s[1]!=42}
        assert all(z['closed'] and z['scope'][0]==12 for z in h12['cuts'])
        for h in (2,4,6,8,10,30,40):
            d.replace([12,h],[s for s in h12['remaining'] if s[:2]==[12,h]],'Dec06/F12/PlaneForest.py')
        assert h12['whole_cells']==sorted({2,4,6,8,10,30,40}-{s[1] for s in h12['remaining']})
        six = get('fixed6')
        ten_twelve = get('fixed1012')
        assert six['scope'] == [18,1,3,18,5,6] and six['closed'] is True
        assert ten_twelve['parent'] == [18,1,3,18] and ten_twelve['closed_v5'] == [10,12]
        assert [z['scope'] for z in ten_twelve['certificates']] == [[18,1,3,18,5,e] for e in (10,12)]
        assert f['refined_cells']['18,1']['v3=18']['open'] == [6,10,12]
        d.replace([18,1,3,18], [], 'Dec06/FixedSix.py + Continuation/Lead/R6FixedEuler.py')
        tails = get('fivetail')
        assert [t['scope'] for t in tails] == [[18,1,3,h] for h in (6,12,16)]
        for t in tails:
            h = t['scope'][-1]
            old = f['refined_cells']['18,1'][f'v3={h}']
            assert old['tail'] == t['bare_tail'] and set(old['open']) <= set(t['source_axis'])
            for e in sorted(set(old['open']) & set(t['exclude'])):
                d.cut(t['scope']+[5,e], 'Dec06/FiveTail.py')
        f18forest=get('f18forest')
        for z in f18forest:
            assert z['scope'][:2] in ([18,1],[18,2],[18,4])
            if z['closed']:
                d.cut(z['scope'],'Dec06/F18Forest.py')
            else:
                assert 'pivot' in z and z['remaining']
                d.replace(z['scope'],z['remaining'],'Dec06/F18Forest.py')
        with TemporaryDirectory(prefix='p19-dec06-') as temp:
            pre=Path(temp)/'f18-forest-replayed.json'
            pre.write_text(json.dumps(f18forest),encoding='ascii')
            subpackets = dict(f18two='F18Two/Verify.py', f18four='F18Four.py',
                              f18onesixteen='F18OneSixteen/Verify.py',
                              f18onesix42='F18OneSixteen/FortyTwo/Verify.py',
                              f18onetwelve='F18OneTwelve/Verify.py', f18onesix='F18OneSix/Verify.py',
                              f18onezerofourteen='F18OneZeroFourteen/Verify.py',
                              f18onezerofour='F18OneZeroFour/Verify.py')
            result.update({k:ex.submit(command,HERE/name,'--predecessor',pre) for k,name in subpackets.items()})
            h4=get('f18four')
            h4roles=Path(temp)/'f18-four-replayed.json'
            h4roles.write_text(json.dumps(h4),encoding='ascii')
            result['f18euler']=ex.submit(command,HERE/'F18FourEuler/Verify.py','--predecessor',pre,h4roles)
            z, sixteen, six42, twelve, sixlow, fourteen, fourzero, euler4 = (
                get(k) for k in (*subpackets,'f18euler') if k!='f18four')
        assert h4['scope']==[18,4] and h4['closed']==(not h4['remaining_scopes'])
        for s in h4['closed_exact_scopes']:
            d.cut(s,'Dec06/F18Four.py')
        assert sorted(s for s in d.scopes if s[:2]==(18,4))==list(map(tuple,h4['remaining_scopes']))
        root=[18,4,13299301,1]
        assert euler4['scope']==root and euler4['closed']==(not euler4['remaining_scopes'])
        assert sorted(map(tuple,euler4['initial_scopes']))==sorted(s for s in d.scopes if s[:4]==tuple(root))
        d.replace(root,euler4['remaining_scopes'],'Dec06/F18FourEuler/Verify.py')
        assert z['scope']==[18,2] and z['closed']==(not z['remaining_scopes'])
        assert list(map(tuple,z['initial_scopes']))==sorted(s for s in d.scopes if s[:2]==(18,2))
        d.replace([18,2],z['remaining_scopes'],'Dec06/F18Two/Verify.py')
        for h in (6,12,16):
            for job in (f'price{h}',f'high{h}'):
                z=get(job)
                assert z['scope']==[18,1,3,h]
                for s in z['closed_exact_scopes']:
                    d.cut(s,'Dec06/PositivePrice.py')
        for h in (6,12,16):
            for z in get(f'four{h}'):
                scope=z['scope']
                assert scope[:5]==[18,1,3,h,5] and z['closed'] is True
                assert scope in initial
                # Independent price covers may overlap an already exhausted forest root.
                if any(s[:len(scope)] == tuple(scope) for s in d.scopes):
                    d.replace(scope,[],'Dec06/FourPrice.py')
        h1start=[list(s) for s in sorted(d.scopes) if s[:2]==(18,1)]
        with TemporaryDirectory(prefix='p19-dec06-h1-') as temp:
            pre=Path(temp)/'f18-one-replayed.json'
            pre.write_text(json.dumps(h1start),encoding='ascii')
            h1,timing['f18one']=command(HERE/'F18One.py','--predecessor',pre)
        assert h1['scope']==[18,1] and h1['initial_scopes']==h1start
        for s in h1['closed_exact_scopes']:
            d.cut(s,'Dec06/F18One.py')
        assert h1['remaining_scopes']==[list(s) for s in sorted(d.scopes) if s[:2]==(18,1)]
        scope=[18,1,3,16,5,10]
        assert sixteen['scope']==scope and sixteen['target_heights']==[4,12]
        assert sixteen['closed']==(not sixteen['remaining_scopes'])
        for e in sixteen['target_heights']:
            root=scope+[12207031,e]
            assert [list(s) for s in sorted(d.scopes) if s[:8]==tuple(root)]==[s for s in sixteen['initial_scopes'] if s[:8]==root], (root,sixteen)
            d.replace(root,[s for s in sixteen['remaining_scopes'] if s[:8]==root], 'Dec06/F18OneSixteen/Verify.py')
        root16=[18,1,3,16]
        assert six42['scope']==root16 and six42['target_v5']==[6,42]
        assert six42['closed']==(not six42['remaining_scopes'])
        for e in six42['target_v5']:
            root=root16+[5,e]
            current=[list(s) for s in sorted(d.scopes) if s[:6]==tuple(root)]
            expected_six42=[s for s in six42['initial_scopes'] if s[:6]==root]
            remaining=[s for s in six42['remaining_scopes'] if s[:6]==root]
            assert current==expected_six42 or (not current and not remaining), (root,current,expected_six42,remaining)
            if current:
                d.replace(root,remaining,'Dec06/F18OneSixteen/FortyTwo/Verify.py')
        root12=[18,1,3,12,5,6]
        assert twelve['scope']==root12 and twelve['closed']==(not twelve['remaining_scopes'])
        assert [list(s) for s in sorted(d.scopes) if s[:6]==tuple(root12)]==twelve['initial_scopes'], (root12,twelve['initial_scopes'])
        d.replace(root12,twelve['remaining_scopes'],'Dec06/F18OneTwelve/Verify.py')
        root6=[18,1,3,6,5,6]
        assert sixlow['scope']==root6 and sixlow['closed']==(not sixlow['remaining_scopes'])
        assert [list(s) for s in sorted(d.scopes) if s[:6]==tuple(root6)]==sixlow['initial_scopes']
        d.replace(root6,sixlow['remaining_scopes'],'Dec06/F18OneSix/Verify.py')
        root14=[18,1,3,0,5,14]
        assert fourteen['scope']==root14 and fourteen['closed']==(not fourteen['remaining_scopes'])
        assert [list(s) for s in sorted(d.scopes) if s[:6]==tuple(root14)]==fourteen['initial_scopes']
        d.replace(root14,fourteen['remaining_scopes'],'Dec06/F18OneZeroFourteen/Verify.py')
        root4=[18,1,3,0,5,4]
        assert fourzero['scope']==root4 and fourzero['closed']==(not fourzero['remaining_scopes'])
        for e in (2,4):
            root=root4+[71,e]
            assert [list(s) for s in sorted(d.scopes) if s[:8]==tuple(root)]==[s for s in fourzero['initial_scopes'] if s[:8]==root]
            d.replace(root,[s for s in fourzero['remaining_scopes'] if s[:8]==root], 'Dec06/F18OneZeroFour/Verify.py')
        ledger = ledger_info(get('ledger'))
        role_only = f['refined_cells']['2,6']['anchor22_interior']
        for part, t in [('anchor',TRIPLES[2]),('x4',TRIPLES[1])]:
            whole = get(part)
            assert whole['key'] == [19,30] and whole['cell'] == [2,6] and whole['cold'] is True
            z = whole[part]
            root = [2,6,*t]
            assert z['predecessor']['scope'] == root
            old = sorted(s for s in initial if s[:5] == root)
            prior = z['predecessor']
            expected = [root+[prior['owner'],e] for e in prior['remaining']] if part=='anchor' else prior['remaining_scopes']
            assert old == sorted(expected)
            rem = z['remaining_scopes']
            assert (not rem) == (t in whole['new_original_exclusions'])
            assert all(not any(s[:len(c)] == c for c in z['closed_exact_scopes']) for s in rem)
            d.replace(root,rem,'Dec06/A22/VerifyDelta.py:'+part)
            if part=='anchor':
                assert len(z['role_only']) == 1 and z['role_only'][0]['scope'] == root
                role_only = z['role_only']
                assert role_only[0].get('subsumed_by_whole_triple',False) == (not rem)
    all_rows = sorted(d.scopes)
    cells = sorted({s[:2] for s in all_rows})
    triples = sorted({s[2:5] for s in all_rows if s[:2]==(2,6)})
    previous_cells=sorted((int(k),h) for k,hs in f['seconds_remaining'].items() for h in hs)
    assert all_rows, 'A complete complement requires the full ledger-closure transition, not this partial replay.'
    return dict(schema='P19I00009Dec06Frontier1', status='OPEN', base=BASE, key=f['key'],
                shard=f['shard'], bound='10^2400', ledger=ledger,
                firsts=sorted({s[0] for s in cells}), cells=[list(s) for s in cells],
                row_counts_by_cell={f'{f},{h}':n for (f,h),n in sorted(Counter(s[:2] for s in all_rows).items())},
                scope_encoding='[f,h,(anchor height only for f=2),prime,exact exponent,...]; zero is absence',
                supplier_obligation=o['missing_lemma'],
                closed_on_this_baseline=dict(second_cells=[list(s) for s in previous_cells if s not in cells],
                                             original_h6_triples=[t for t in f['h6_triples_remaining'] if tuple(t) not in triples]),
                original_h6_triples=[list(s) for s in triples],
                independent_anchor22_interior=role_only,
                changes=d.changes, rows=[price_task(list(s)) for s in all_rows]), timing


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    p.add_argument('--workers', type=int, default=4, choices=range(1,9))
    p.add_argument('--frontier', type=Path, default=HERE/'Frontier.json',
                   help='frontier output for --write, or expected frontier for --check')
    args = p.parse_args()
    t=perf_counter()
    out, timing = main(args)
    dest = args.frontier
    if args.write:
        dest.write_text(json.dumps(out, indent=2, sort_keys=True)+'\n',encoding='ascii')
    if args.check:
        assert out == json.loads(dest.read_bytes())
    print(json.dumps(dict(status=out['status'], key=out['key'], cells=out['cells'],
                          original_h6_triples=out['original_h6_triples'], rows=len(out['rows']),
                          seconds=round(perf_counter()-t,3), timings=timing),sort_keys=True),flush=True)
