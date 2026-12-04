"""Read-only, single-process observer for checked-in V22 family trees.

The stock verifier does all acceptance checks. A single source-anchored
observer records preorder states (including early size and OPEN leaves). No
certificate, stock verifier, search engine, or frontier ledger is rewritten.
"""
from collections import Counter
from hashlib import sha256
import inspect
import json
from pathlib import Path
import re
import sys
from time import process_time, process_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Check as C

sys.path.insert(0, str(C.R/'ProofTreeV22'))
import Verify as V
from BigPrime import load_registry


def observer_replay():
    src = inspect.getsource(V.verify_summary)
    anchor = '        row = rows[next_row]\n        next_row += 1\n'
    C.require(src.count(anchor) == 1, 'stock traversal anchor changed')
    src = src.replace(anchor, anchor + '        observe(state, depth, row, next_row)\n')
    scope = dict(vars(V), observe=None)
    exec(compile('from __future__ import annotations\n' + src, V.__file__, 'exec', dont_inherit=True), scope)
    return scope['verify_summary'], scope


def input_trees(e):
    base = C.R/f'Dec04Frontier2400/Root19{e:02}'
    if e == 20:
        axes = re.compile(r'Q68443621f([0-9]+)\.v22')
        q, present = 68443621, ()
        prior = {rec['f'] for s in (base/'Receipt.jsonl').read_text(encoding='utf-8').splitlines()
                 if (rec := json.loads(s)).get('f') is not None}
        expected = None
        reg = load_registry(base/'Registry.json')
    else:
        axes = re.compile(r'([0-9]+)\.tree')
        receipt = C.read(base/'Receipt.json')
        q, present = receipt['pivot'], receipt['mandatory']
        C.require(receipt['key'] == [19,e], 'receipt belongs to a different key')
        prior = set(receipt['excluded'])
        expected = {int(f):rec['sha256'] for f,rec in receipt['proofs'].items()}
        reg = None
    C.require(C.sigma(19,e) % q == 0 and all(C.sigma(19,e)%p == 0 for p in present),
              'unattached pivot or mandatory prime')
    files = []
    for path in sorted((base/'Certificates').iterdir()):
        m = axes.fullmatch(path.name)
        if not m:
            continue
        f = int(m[1])
        raw = path.read_bytes().replace(b'\r\n', b'\n')
        digest = sha256(raw).hexdigest()
        C.require(expected is None or digest == expected.get(f), 'receipt tree digest mismatch')
        seed = f'V22SEED1\nbound 2400\nexact 19 {e}\nexact {q} {f}\n'
        seed += ''.join(f'present {p}\n' for p in present)
        files.append((f, seed, raw.decode('ascii'), reg))
    C.require({a[0] for a in files} == prior and len(files) == len(prior), 'tree corpus differs from receipt')
    return files


def stock_selected(state, ar, names):
    exact = dict(state.exact)
    return sorted(p for p in names if p not in exact and (p in state.present or ar.d%p == 0))


def node_bounds(state, ar, selected):
    lo = dict(state.exact)
    for p in selected:
        c = V._vp(ar.d,p)[0]
        even = V._next(c,2,2)
        euler = V._next(c,1,4) if p%4 == 1 and not state.euler else even
        lo[p] = min(even,euler)
    return lo


def measure():
    records = C.load_guards()
    keys, _ = C.family()
    names = {p for rows,_ in records for p,_ in rows}
    replay, namespace = observer_replay()
    cached = [json.loads(s) for s in (C.HERE/'TreeReceipt.jsonl').read_text(encoding='ascii').splitlines()]
    C.require(len(cached) == len(keys)+1, 'tree receipt row count mismatch')
    results = {}
    for i, (_, e) in enumerate(keys):
        metric = Counter({k:0 for k in ('trees','nodes','open_leaves','guard_matches','first_hits',
                    'covered_descendants','guard_open_leaves','direct_positive','guard_not_direct',
                    'guard_already_over_or_minover','stock_over','stock_minover','stock_ban_abund')})
        ops, per_guard = Counter(), [0]*len(records)
        elapsed = Counter()
        tree_examples = []
        for f, seed, cert, registry in input_trees(e):
            first_depth = None
            before = metric['guard_matches']
            def observe(state, depth, row, _line):
                nonlocal first_depth
                metric['nodes'] += 1
                op = row[0]
                ar = V._arithmetic(state)
                if first_depth is not None and depth <= first_depth:
                    first_depth = None
                if first_depth is not None:
                    metric['covered_descendants'] += 1
                if ar.conflict:
                    return
                selected = stock_selected(state, ar, names | state.present)
                lo = node_bounds(state,ar,selected)
                t = process_time_ns()
                hit = tuple(i for i,(rows,_) in enumerate(records) if C.implies(lo,rows))
                elapsed['lookup'] += process_time_ns()-t
                t = process_time_ns()
                direct = V._min_abundancy(state, ar, selected) > 2
                elapsed['direct'] += process_time_ns()-t
                metric['direct_positive'] += direct
                if not hit:
                    return
                metric['guard_matches'] += 1
                metric['guard_not_direct'] += not direct
                metric['guard_open_leaves'] += op == 'open'
                metric['guard_already_over_or_minover'] += op in ('over','minover')
                if first_depth is None:
                    metric['first_hits'] += 1
                    first_depth = depth
                ops[op] += 1
                for i in hit:
                    per_guard[i] += 1
            namespace['observe'] = observe
            t = process_time()
            verdict = replay(seed, cert, registry=registry, collect_open=False)
            elapsed['all'] += process_time()-t
            metric['trees'] += 1
            metric['open_leaves'] += verdict.open_leaves
            for op in ('over','minover','ban_abund'):
                metric['stock_'+op] += verdict.operators.get(op.replace('_','-'),0)
            C.require(verdict.proved, 'a checked-in historical exclusion did not cold-replay')
            if metric['guard_matches'] > before:
                tree_examples.append(f)
        C.require(metric['guard_not_direct'] == 0, 'matched guard would beat stock arithmetic')
        results[e] = dict(metric) | dict(per_guard=per_guard, hit_operators=dict(ops), matching_fibers=tree_examples,
                                        cpu={k:round(v if k == 'all' else v/1e9,4) for k,v in elapsed.items()})
        C.require({str(e):{k:v for k,v in results[e].items() if k != 'cpu'}} ==
                  {key:{k:v for k,v in rec.items() if k != 'cpu'} for key,rec in cached[i].items()},
                  'non-timing tree receipt mismatch')
        print(json.dumps({e:results[e]}), flush=True)
    totals = {k:sum(r[k] for r in results.values()) for k,v in next(iter(results.values())).items() if type(v) is int}
    recorded = dict(total=totals, per_guard=[sum(r['per_guard'][i] for r in results.values())
                                           for i in range(len(records))])
    C.require(recorded == cached[-1], 'aggregate tree receipt mismatch')
    print(json.dumps(recorded), flush=True)


if __name__ == '__main__':
    measure()
