"""Construct benchmark scopes from frozen V22 and P19 evidence, never solver output."""
import argparse
import json
from pathlib import Path
import sys
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Check import HERE, authenticate, check, load, scope
from Arithmetic import floor
from Verify import _arithmetic, _blocks, _seed
from Search import discover
from Frontier import open_queries

RESEARCH = HERE.parents[1]
P19 = RESEARCH / 'P19I00009'
REGISTRY = RESEARCH / 'Dec04Frontier2400' / 'Root1930' / 'Registry.json'
T = 243270318891483838103593381595151809701
PIVOT = {2: 1517447385988826624856071573502814124388188817307601190223067900871037679977,
         12: 130027, 18: 42409}
REGRESSION = '7x12.new7.42-2-8.h166'


def seeds(wide=False):
    v22 = open_queries()
    cases = {k: {'rows': sorted(map(list, q.rows)), 'ban': list(q.bans), 'present': []}
             for k, q in v22.items() if q.supported and q.key != (7, 18)
             and (wide or k == REGRESSION or k in ('3x12.B', '31x268.f102')
                  or (k.startswith(('11x4.f', '13x4.f')) and int(k.split('.f')[1]) >= 150))}
    reg_all = load(REGISTRY)['ecpp']
    reg = {str(p): reg_all[str(p)] for p in (T, PIVOT[2])}
    for f, hs in load(P19 / 'Coverage.json')['seconds_remaining'].items():
        f = int(f)
        for h in hs:
            k = f'19x30.f{f}.h{h}'
            cases[k] = {'rows': sorted([[19, 30], [T, f], [PIVOT[f], h]]), 'ban': [], 'present': []}
    return {'digits': 2400, 'registry': reg, 'scopes': cases}


def run(queries, args):
    for learn in (False, True):
        start = process_time()
        proof, metrics = discover(queries, args.rough, args.depth, args.nodes, learn, args.minimize)
        search_cpu = process_time() - start
        serialized = json.dumps(proof, separators=(',', ':'))+'\n'
        start = process_time()
        replay = check(queries, proof)
        verify_cpu = process_time() - start
        record = dict(learn=learn, search_cpu=search_cpu, verify_cpu=verify_cpu,
                      certificate_bytes=len(serialized), closed=[k for k, v in replay['results'].items() if v == 'PROVED'],
                      open=sum(v == 'OPEN' for v in replay['results'].values()), **metrics)
        print(json.dumps(record), flush=True)
        if args.output:
            args.output.mkdir(parents=True, exist_ok=True)
            (args.output / 'Query.json').write_text(json.dumps(queries, indent=2)+'\n', encoding='ascii')
            (args.output / f'Proof{"Learn" if learn else "Plain"}.json').write_text(serialized, encoding='ascii')


def compare_root(queries, rough):
    """Compare the two anonymous size rules, not the full V22 engine."""
    prime = authenticate(queries['registry'])
    reg = lambda p: bool(prime(p))
    bound = 10**queries['digits']
    stronger_than_bare, strongest_ratio, both_open, v22_closed, v23_closed = 0, (1, 1, None), 0, [], []
    v22_cpu = v23_cpu = 0.0
    for k, q in queries['scopes'].items():
        s = scope(q, prime)
        text = f"V22SEED1\nbound {queries['digits']}\n" + ''.join(f'exact {p} {e}\n' for p, e in s[0])
        text += ''.join(f'ban {p}\n' for p in sorted(s[1]))
        start = process_time()
        _, st = _seed(text, registry=reg)
        ar = _arithmetic(st)
        old = ar.conflict or ar.x*ar.d > bound or ar.sigma > 2*ar.x or _blocks(st, ar, rough, bound)
        v22_cpu += process_time() - start
        start = process_time()
        reason, low, _ = floor(*s, bound, rough)
        v23_cpu += process_time() - start
        if old:
            v22_closed.append(k)
        if reason:
            v23_closed.append(k)
        if not old and reason is None:
            both_open += 1
        bare = ar.x*ar.d
        if not ar.conflict and low > bare:
            stronger_than_bare += 1
            a, b, _ = strongest_ratio
            if low*b > a*bare:
                strongest_ratio = (low, bare, k)
    a, b, k = strongest_ratio
    print(json.dumps(dict(root_only=True, stronger_than_bare=stronger_than_bare,
                          max_size_multiplier_floor=a//b, max_size_multiplier_scope=k,
                          both_open=both_open, v22_closed=v22_closed, v23_closed=v23_closed,
                          v22_cpu=v22_cpu, v23_cpu=v23_cpu)), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wide', action='store_true')
    parser.add_argument('--compare-root', action='store_true')
    parser.add_argument('--minimize', action='store_true')
    parser.add_argument('--match', action='append', default=[])
    parser.add_argument('--rough', type=int, default=100)
    parser.add_argument('--depth', type=int, default=0)
    parser.add_argument('--nodes', type=int, default=500)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    queries = seeds(args.wide)
    if args.match:
        queries['scopes'] = {k: v for k, v in queries['scopes'].items() if any(k.startswith(m) for m in args.match)}
    used = {str(p) for s in queries['scopes'].values() for p, _ in s['rows']}
    queries['registry'] = {p: v for p, v in queries['registry'].items() if p in used}
    print(json.dumps(dict(scopes=len(queries['scopes']), rough=args.rough, depth=args.depth, nodes=args.nodes)), flush=True)
    if args.compare_root:
        compare_root(queries, args.rough)
    else:
        run(queries, args)
