"""Cold replay direct forced-prime cuts and shallow owner splits of h38."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from H38Sizes import B, replay
from BigPrime import PrimeRegistry
from Verify import MAX_DEPTH, _arithmetic, _seed, _split, verify_summary

PARENT = 'ab7ef1c06fdcb4b88df347445cc50193843ae6fff0df50662fe46616cf674649'


def rebuild(b_dir):
    if not __debug__:
        raise ValueError('assertions must be enabled')
    seed, parent, registry, receipt, (atomic, seed_text, splice) = replay(b_dir)
    assert receipt['graft_sha256'] == PARENT and receipt['after'] == [26966, 539]
    with gzip.open(HERE / 'H38Breadth.json.gz', 'rt', encoding='ascii') as f:
        bundle = json.load(f)
    assert bundle['parent_sha256'] == PARENT
    extras = PrimeRegistry(bundle['ecpp'])
    prime = lambda q: registry(q) or extras(q)
    by_row = {r['row']:r for r in bundle['patches']}
    assert len(by_row) == len(bundle['patches']) and by_row
    grafts, child_count = {}, 0
    bound, _ = _seed(seed, registry)

    def selected(i, depth, state):
        nonlocal child_count
        if i not in by_row:
            return
        item = by_row[i]
        exact = seed_text(2400, state)
        lines = item['proofs']
        if 'owner' in item:
            assert depth == item['depth'] and sha256(exact.encode('ascii')).hexdigest()==item['seed_sha256']
            q = item['owner']
            assert depth < MAX_DEPTH and prime(q)
            heights = [dict(s.exact)[q] for s in _split(state,_arithmetic(state),q,bound)]
            assert heights == item['heights'] and len(lines) == len(heights)
            lines = [f'split {q}', *lines]
        else:
            assert len(lines) == 1
        check = verify_summary(exact,'V22CERT1\n'+'\n'.join(lines)+'\n',registry=prime,
                               depth_limit=MAX_DEPTH-depth,collect_open=False)
        assert check.proved
        grafts[i] = lines
        child_count += check.closed_leaves

    start = verify_summary(seed,parent,registry=registry,collect_open=False,open_selector=selected)
    assert (start.closed_leaves,start.open_leaves)==(26966,539) and grafts.keys()==by_row.keys()
    updated = splice(parent,parent.splitlines(),grafts)
    remainder = []

    def residual(i, depth, state):
        remainder.append(dict(row=i,depth=depth,seed=seed_text(2400,state)))

    final = verify_summary(seed,updated,registry=prime,collect_open=False,open_selector=residual)
    assert (final.closed_leaves,final.open_leaves)==(26966+child_count,539-len(grafts))
    assert [final.closed_leaves,final.open_leaves]==bundle['after']
    stats = dict(status='OPEN' if final.open_leaves else 'PROVED',key=[19,30],f=12,h=38,
                 parent_sha256=PARENT,graft_sha256=sha256(updated.encode('ascii')).hexdigest(),
                 before=[26966,539],after=bundle['after'],closed_whole_prefixes=len(grafts),
                 new_terminals=child_count,direct=sum('owner' not in x for x in by_row.values()))
    frozen = json.dumps({**stats,'frontier':remainder},sort_keys=True)+'\n'
    assert gzip.decompress((HERE / 'H38Open25.json.gz').read_bytes()) == frozen.encode('ascii')
    return seed, updated, prime, stats, remainder, (atomic, seed_text, splice)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--b-dir', type=Path, default=B)
    p.add_argument('--frontier', type=Path, help='export exact open states after cold verification')
    args = p.parse_args()
    _, _, _, stats, remainder, (atomic, _, _) = rebuild(args.b_dir)
    if args.frontier:
        if args.frontier.resolve().parent == HERE:
            p.error('export outside the certificate directory')
        atomic(args.frontier,json.dumps({**stats,'frontier':remainder},sort_keys=True)+'\n')
    print(json.dumps(stats,sort_keys=True))


if __name__=='__main__':
    main()
