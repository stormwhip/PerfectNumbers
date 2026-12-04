"""Check an integer root-floor / complete one-axis census against a separate query."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Kernel
from Arithmetic import floor as stock_floor
from Check import (MAX_DIGITS, MAX_ROUGH, authenticate, child,
                   domain, identity, integer, load, require, schema, scope)


def prepare(query):
    schema(query, 'digits registry scopes')
    bound = 10**integer(query['digits'], 1, MAX_DIGITS)
    prime = authenticate(query['registry'])
    require(type(query['scopes']) is dict and 0 < len(query['scopes']) <= 20,
            'scope count outside pilot limit')
    states = {key: scope(value, prime) for key, value in query['scopes'].items()}
    return bound, prime, states


def result(state, bound, rough, mode, include_floor=True):
    if mode == 'stock':
        why, n, _ = stock_floor(*state, bound, rough)
    else:
        why, n, _ = Kernel.floor(*state, bound, rough)
    return [why or 'OPEN', format(n, 'x')] if include_floor else [why or 'OPEN']


def check(query, proof):
    schema(proof, 'schema query_sha256 rough mode rows')
    require(proof['schema'] == 'AOE-CYCLO-CENSUS-1' and proof['query_sha256'] == identity(query),
            'query binding mismatch')
    require(proof['mode'] in ('stock', 'qr'), 'unknown arithmetic mode')
    rough = integer(proof['rough'], 2, MAX_ROUGH)
    bound, prime, states = prepare(query)
    schema(proof['rows'], ' '.join(states))
    report = {}
    for key, state in states.items():
        row = proof['rows'][key]
        schema(row, 'root axis children')
        want = result(state, bound, rough, proof['mode'])
        require(row['root'] == want, f'{key}: wrong root floor or outcome')
        yes = want[0] != 'OPEN'
        es = []
        if row['axis'] is not None:
            require(not yes, 'unexpected split below terminal')
            axis = prime(row['axis'])
            es = domain(state, axis, bound)
            require(len(es) <= 800, 'axis outside pilot limit')
        require(type(row['children']) is list and len(row['children']) == len(es), 'incomplete axis')
        cut = 0
        for e, row_e in zip(es, row['children']):
            require(type(row_e) is list and len(row_e) == 2 and type(row_e[0]) is int and row_e[0] == e,
                    'wrong or repeated exponent')
            want_e = result(child(state, axis, e), bound, rough, proof['mode'], include_floor=False)
            require(row_e[1:] == want_e, f'{key}: false child result')
            cut += want_e[0] != 'OPEN'
        status = 'PROVED' if yes or (row['axis'] is not None and cut == len(es)) else 'OPEN'
        report[key] = dict(status=status, root_reason=want[0], root_digits=len(str(int(want[1], 16))) if not yes else None, child_cuts=cut,
                           child_open=len(es)-cut)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('proof', type=Kernel.Path)
    args = parser.parse_args()
    start, cpu = perf_counter(), process_time()
    proof = load(args.proof)
    checked = check(load(Kernel.HERE / 'Query.json'), proof)
    print(json.dumps(dict(results=checked, bytes=args.proof.stat().st_size,
                          wall_seconds=perf_counter()-start, cpu_seconds=process_time()-cpu)))
