"""Bounded discovery driver. Replay.py never imports this file."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Kernel
from Check import child, domain, identity, load
from Replay import prepare, result

R = 1000
T = 243270318891483838103593381595151809701
AXES = {'13x6.f4': 151841, '19x30.f12': 130027}


def make_query():
    research = Kernel.HERE.parents[2]
    entries = load(research / 'Dec04Frontier2400/Root1930/Registry.json')['ecpp']
    return dict(digits=2400, registry={str(T): entries[str(T)]}, scopes={
        '13x6.f4': dict(rows=[[13, 6], [5229043, 4]], ban=[7, 11, 19, 31], present=[]),
        '19x30.f12': dict(rows=[[19, 30], [T, 12]], ban=[], present=[]),
    })


def discover(query, mode):
    bound, prime, states = prepare(query)
    proof = dict(schema='AOE-CYCLO-CENSUS-1', query_sha256=identity(query), rough=R, mode=mode, rows={})
    for key, state in states.items():
        root = result(state, bound, R, mode)
        axis = prime(AXES[key]) if root[0] == 'OPEN' else None
        es = domain(state, axis, bound) if axis else []
        proof['rows'][key] = dict(root=root, axis=axis, children=[
            [e, *result(child(state, axis, e), bound, R, mode, include_floor=False)] for e in es])
        if axis is not None:
            print(json.dumps(dict(key=key, axis=axis, exponents=len(es))))
    return proof


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['stock', 'qr'])
    parser.add_argument('--write', action='store_true', help='write frozen artifacts in this pilot directory')
    args = parser.parse_args()
    query_path = Kernel.HERE / 'Query.json'
    query = make_query()
    if not args.write and query != load(query_path):
        raise SystemExit('frozen query does not match the source registry and scopes')
    time, cpu = perf_counter(), process_time()
    proof = discover(query, args.mode)
    discovery_wall, discovery_cpu = perf_counter()-time, process_time()-cpu
    text = json.dumps(proof, separators=(',', ':'))+'\n'
    if args.write:
        query_path.write_bytes((json.dumps(query, indent=2)+'\n').encode('ascii'))
        (Kernel.HERE / f'{args.mode}.json').write_bytes(text.encode('ascii'))
    elif proof != load(Kernel.HERE / f'{args.mode}.json'):
        raise SystemExit('discovery differs from frozen proof')
    print(json.dumps(dict(mode=args.mode, wall_seconds=discovery_wall,
                          cpu_seconds=discovery_cpu, bytes=len(text))))
