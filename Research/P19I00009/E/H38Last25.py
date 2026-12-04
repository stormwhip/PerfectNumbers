"""Cold replay three complete stock grafts on the exact 25-open h38 frontier."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from H38Breadth import B, rebuild
from BigPrime import PrimeRegistry
from Verify import MAX_DEPTH, verify_summary

PARENT = '1569cbb9d8b5a3edacbc1db3749c47a2b85fafd1b93761d9178fba1ce3149e73'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--b-dir', type=Path, default=B)
    p.add_argument('--frontier', type=Path, help='export the exact final 22-state complement')
    args = p.parse_args()
    if not __debug__:
        p.error('assertions must be enabled')
    seed, parent, reg, receipt, old, (atomic, seed_text, splice) = rebuild(args.b_dir)
    assert receipt['graft_sha256'] == PARENT and receipt['after'] == [27800,25]
    data = json.loads((HERE / 'H38Last25.json').read_bytes())
    assert data['parent_sha256'] == PARENT
    extra = PrimeRegistry(data['ecpp'])
    prime = lambda q: reg(q) or extra(q)
    open_rows = {s['row']:s for s in old}
    assert len(open_rows) == len(old) == 25
    grafts, counts = {}, {}
    for item in data['rows']:
        i = item['row']
        assert i not in grafts
        leaf = open_rows[i]  # Derived by the full root verifier, not read from the packet.
        assert leaf['depth'] == item['depth']
        assert sha256(leaf['seed'].encode('ascii')).hexdigest() == item['seed_sha256']
        rules = item['proofs']
        check = verify_summary(leaf['seed'],'V22CERT1\n'+'\n'.join(rules)+'\n',registry=prime,
                               depth_limit=MAX_DEPTH-leaf['depth'],collect_open=False)
        assert check.proved
        grafts[i], counts[i] = rules, check.closed_leaves
    assert counts == {45369:40,45432:29,45586:26}
    merged = splice(parent,parent.splitlines(),grafts)
    left = []

    def collect(i, depth, state):
        left.append(dict(row=i,depth=depth,seed=seed_text(2400,state)))

    final = verify_summary(seed,merged,registry=prime,collect_open=False,open_selector=collect)
    assert (final.closed_leaves,final.open_leaves) == (27895,22)
    assert [(x['depth'],x['seed']) for x in left] == [(x['depth'],x['seed']) for x in old if x['row'] not in grafts]
    stats = dict(status='OPEN',key=[19,30],f=12,h=38,parent_sha256=PARENT,
                 graft_sha256=sha256(merged.encode('ascii')).hexdigest(),before=[27800,25],after=[27895,22],
                 closed_whole_prefixes=counts)
    if args.frontier:
        if args.frontier.resolve().parent == HERE:
            p.error('export outside the certificate directory')
        atomic(args.frontier,json.dumps({**stats,'frontier':left},sort_keys=True)+'\n')
    print(json.dumps(stats,sort_keys=True))


if __name__=='__main__':
    main()
