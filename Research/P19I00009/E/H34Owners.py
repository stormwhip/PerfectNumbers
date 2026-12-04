"""Cold replay h34 owner splits and export the exact residual states."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Pilot34 import ROOT_SEED, PARENT_SHA, ROW, RESEARCH
from BigPrime import PrimeRegistry, load_registry
from Run import atomic, seed_text, splice_open_rows
from Verify import MAX_DEPTH, _arithmetic, _seed, _split, verify_summary

PILOT_SHA = '26af7d414374add407fb8e77e820c3fe0f2c6e8c1d3b5f7442d935950d15f41b'


def digest(s):
    return sha256(s.encode('ascii')).hexdigest()


def replay(packet):
    reg = load_registry(RESEARCH / 'Dec04Frontier2400/Root1930/Registry.json')
    extra = PrimeRegistry(packet['ecpp'])
    prime = lambda q: reg(q) or extra(q)
    assert packet['parent_sha256'] == PILOT_SHA
    with gzip.open(HERE / 'Pilot34Parent.v22.gz', 'rt', encoding='ascii') as f:
        original = f.read()
    assert digest(original) == PARENT_SHA and original.splitlines()[ROW].split() == ['open']
    pilot = (HERE / 'Pilot34.v22').read_text(encoding='ascii').splitlines()[1:]
    parent = splice_open_rows(original, original.splitlines(), {ROW: pilot})
    assert digest(parent) == PILOT_SHA
    rows = {}

    def pick(i, depth, state):
        rows[i] = depth, state

    initial = verify_summary(ROOT_SEED, parent, registry=reg, collect_open=False, open_selector=pick)
    assert (initial.closed_leaves, initial.open_leaves) == (13003, 173)
    bound, _ = _seed(ROOT_SEED, reg)
    grafts, removed, partial, added_closed = {}, [], [], 0
    for entry in packet['splits']:
        i, q = entry['row'], entry['owner']
        assert i not in grafts and prime(q)
        depth, state = rows[i]
        assert depth == entry['depth'] and depth < MAX_DEPTH
        assert digest(seed_text(2400, state)) == entry['seed_sha256']
        children = list(_split(state, _arithmetic(state), q, bound))
        assert [dict(s.exact)[q] for s in children] == entry['heights']
        lines = [f'split {q}', *entry['proofs']]
        assert len(lines) == 1 + len(children)
        seed = seed_text(2400, state)
        v = verify_summary(seed, 'V22CERT1\n'+'\n'.join(lines)+'\n', registry=prime,
                           depth_limit=MAX_DEPTH-depth, collect_open=False)
        assert v.closed_leaves > 0 or v.proved
        assert v.open_leaves == sum(x == 'open' for x in entry['proofs'])
        if v.proved:
            removed.append(dict(parent_row=i, depth=depth, seed=seed, owner=q,
                                heights=entry['heights'], closed=v.closed_leaves))
        else:
            partial.append(dict(parent_row=i, depth=depth, seed=seed, owner=q,
                                excluded_heights=[e for e,x in zip(entry['heights'],entry['proofs']) if x!='open'],
                                open_heights=[e for e,x in zip(entry['heights'],entry['proofs']) if x=='open']))
        added_closed += v.closed_leaves
        grafts[i] = lines
    assert 1 <= len(grafts) <= 3
    graft = splice_open_rows(parent, parent.splitlines(), grafts)
    frontier = []

    def emit(i, depth, state):
        frontier.append(dict(row=i, depth=depth, seed=seed_text(2400, state)))

    result = verify_summary(ROOT_SEED, graft, registry=prime, collect_open=False, open_selector=emit)
    expected_open = 173-len(grafts)+sum(len(rec['open_heights']) for rec in partial)
    assert (result.closed_leaves, result.open_leaves) == (13003+added_closed, expected_open)
    summary = dict(status='PROVED' if result.proved else 'OPEN', key=[19,30], f=18,h=34,
                   parent_sha256=PILOT_SHA, graft_sha256=digest(graft),
                   before=[13003,173], after=[result.closed_leaves,result.open_leaves],
                   whole_prefixes_removed=removed, partial_splits=partial)
    return summary, frontier, graft


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--tree', type=Path)
    cli.add_argument('--frontier', type=Path, help='emit exact residual seeds with graft-relative row IDs')
    opts = cli.parse_args()
    assert __debug__
    bundle = HERE / 'H34Owners.json'
    summary, frontier, graft = replay(json.loads(bundle.read_bytes()))
    complement = json.dumps({**summary,'frontier':frontier},sort_keys=True)+'\n'
    assert gzip.decompress((HERE / 'H34Open170.json.gz').read_bytes()) == complement.encode('ascii')
    for path, text in [(opts.tree,graft), (opts.frontier,complement)]:
        if path is not None:
            if path.resolve().parent == HERE:
                cli.error('export to a separate directory, not the certificate directory')
            atomic(path, text)
    print(json.dumps(summary,sort_keys=True))


if __name__=='__main__':
    main()
