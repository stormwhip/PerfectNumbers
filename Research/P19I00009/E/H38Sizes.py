"""Cold replay the 51 cache-derived size terminals on B's independently guarded h38 parent."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BUNDLE = HERE / 'H38Sizes.json'
B = HERE.parent / 'B'
STOCK = HERE.parents[1] / 'ProofTreeV22'
sys.path[:0] = [str(B), str(STOCK)]
from BigPrime import PrimeRegistry
from Verify import MAX_DEPTH, verify_summary

PARENT_SHA = '37530fba7c1fc34fa294d5e5f115eb22e7092fe6726792bfe2eff3123a379612'


def replay(b_dir):
    """Return the verified graft and the stock objects needed to extend it."""
    sys.path.insert(0, str(b_dir.resolve()))
    from Abundance import guards
    from Domain import R, registry
    # B uses an unrelated PairedAudit module also named Frontier. Run imports
    # its stock Frontier at module load, so isolate that import temporarily.
    paired_frontier = sys.modules.pop('Frontier')
    sys.path.insert(0, str(STOCK))
    try:
        from Run import atomic, seed_text, splice_open_rows
    finally:
        sys.path.pop(0)
        sys.modules['Frontier'] = paired_frontier

    if not __debug__:
        raise SystemExit('run with assertions enabled')
    bans = guards(38)
    assert bans == [5, 11, 17, 23, 29]
    seed = R.seed(12, 38) + ''.join(f'ban {q}\n' for q in bans)
    packet = BUNDLE.read_bytes()
    data = json.loads(packet)
    assert data['parent_sha256'] == PARENT_SHA
    parent = b_dir / 'Packets/H38Resume.v22.gz'
    with gzip.open(parent, 'rt', encoding='ascii') as f:
        tree = f.read()
    assert sha256(tree.encode('ascii')).hexdigest() == PARENT_SHA
    base = registry()
    additions = PrimeRegistry(data['ecpp'])
    prime = lambda q: base(q) or additions(q)
    rows = {int(key): val for key,val in data['rows'].items()}
    assert len(rows) == 51 and len(data['rows']) == 51
    observed = {}

    def pick(i, depth, state):
        if i in rows:
            observed[i] = depth, state

    initial = verify_summary(seed, tree, registry=base, collect_open=False, open_selector=pick)
    assert (initial.closed_leaves, initial.open_leaves) == (26915, 590) and observed.keys() == rows.keys()
    grafts = {}
    for i, spec in sorted(rows.items()):
        depth, state = observed[i]
        assert depth == spec['depth'] and 0 <= depth <= MAX_DEPTH
        labels = spec['factors']
        assert labels == sorted(set(labels)) and all(type(q) is int and prime(q) for q in labels)
        row = 'size ' + ' '.join(map(str, labels))
        check = verify_summary(seed_text(2400, state), f'V22CERT1\n{row}\n', registry=prime,
                               depth_limit=MAX_DEPTH-depth, collect_open=False)
        assert (check.closed_leaves, check.open_leaves) == (1, 0)
        grafts[i] = [row]
    result = splice_open_rows(tree, tree.splitlines(), grafts)
    final = verify_summary(seed, result, registry=prime, collect_open=False)
    assert (final.closed_leaves, final.open_leaves) == (26966, 539)
    receipt = dict(status='OPEN', scope=[19, 30, 12, 38], before=[26915, 590], after=[26966, 539],
                   parent_sha256=PARENT_SHA, bundle_sha256=sha256(packet.replace(b'\r\n', b'\n')).hexdigest(),
                   graft_sha256=sha256(result.encode('ascii')).hexdigest())
    return seed, result, prime, receipt, (atomic, seed_text, splice_open_rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--b-dir', type=Path, default=B, help='B module and tracked packet directory')
    parser.add_argument('--output', type=Path, help='optional path for the verified, uncompressed grafted tree')
    opts = parser.parse_args()
    _, result, _, receipt, (atomic, _, _) = replay(opts.b_dir)
    print(json.dumps(receipt))
    if opts.output:
        if opts.output.resolve() in {(opts.b_dir / 'Packets/H38Resume.v22.gz').resolve(), BUNDLE.resolve()}:
            parser.error('output must not overwrite a proof input')
        atomic(opts.output, result)


if __name__ == '__main__':
    main()
