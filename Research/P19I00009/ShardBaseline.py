"""Offline reconstruction of the historical P19_I00009 divisor-shard residual."""
import json
from hashlib import sha256
from pathlib import Path
import sys

H = Path(__file__).resolve().parent
R = H.parent
SHARD, KEY, B = 'P19_I00009', [19, 30], 10**2400
LEDGER_PIN = '9b01908ef4a80a4fb6f24d5141a67779d87532211aaa768609b384d265bd3eda'


def replay():
    if not __debug__:
        raise RuntimeError('assertions required')
    sys.path[:0] = [str(R / d) for d in ('P19I00006', 'ProofTreeV22', 'TeichmullerValuation', 'Session20261126')]
    from ReplayBaseline import catalog, load, pinned, sigma
    from VerifyTeichmullerValuation2400 import Profile, check_lemmas, forbidden, verify_even_exponent
    from TreeCheck import verify as verify_tree
    from Ledger import incidence

    shards = catalog()   # Rebuilds every original shard from the actual cover rules.
    import csv
    rows = csv.DictReader(pinned('FermatRootValuation/Results.csv').decode('ascii').splitlines())
    row, = (r for r in rows if r['shard'] == SHARD)
    assert (row['p'], row['d'], row['mode']) == ('19', '30', 'divisor')
    manifest, = (r for r in load('TeichmullerValuation/Audit2400.json')['open_manifest'] if r['id'] == SHARD)
    assert manifest == dict(root=19, index=9, count=287, exponent=30, exact=False, id=SHARD)
    fit = []
    a = 30
    while 19**a * sigma(19, a) <= B:
        fit.append(a)
        a += 62
    assert fit == list(range(30, 960, 62)) and a == 960
    assert check_lemmas(19) and forbidden(19) == ()
    profile = Profile(19)
    cuts = [e for e in fit if verify_even_exponent(19, e, profile)[0]]
    assert cuts == [774, 836, 898]
    rem = set(fit) - set(cuts)
    stages = {'Teichmuller': cuts}
    assert not rem & {a for p, a in load('TeichmullerValuation/GeminiBatchAudit2400.json')['verified_exponents'] if p == 19}
    steps = (
        ('EveningMerge/Audit.json', 'accepted_actuals', [464, 650, 712]),
        ('NightMerge/Audit.json', 'new_actuals', [154, 216, 278, 340, 402, 526, 588]),
        ('Nov25/Delta.json', 'new_actuals', []),
        ('Midday/Delta.json', 'new_actuals', []),
        ('Session20261126/Delta.json', 'new_actuals', [92]),
        ('FinalSprint/Delta.json', 'new_actuals', []),
    )
    for path, field, expected in steps:
        old = load(path)
        hits = rem & {a for p, a in old[field] if p == 19}
        assert sorted(hits) == expected, path
        rem -= hits
        stages[path] = expected
        record, = (r for r in old['remaining_shards'] if r['id'] == SHARD)
        assert all(record[k] == v for k, v in manifest.items()) and sorted(rem) == record['remaining_actuals'], path
        if hits == {92}:
            proof, = (r for r in old['proofs'] if r['packet'] == 'Tree19x92.json.gz')
            assert proof['seed'] == [19, 92] and proof['actuals'] == [92]
            relative = 'Session20261126/' + proof['packet']
            pinned(relative, proof['sha256'])
            p, e, (leaves, splits, _) = verify_tree(R / relative)
            assert (p, e, leaves, splits) == (19, 92, 63, 4)
    assert rem == {30}

    raw = (R / 'P19I00006/OpenFrontier.json').read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == LEDGER_PIN
    ledger = json.loads(raw)
    forward, reverse = ledger['ShardRemainders'], ledger['KeyToShards']
    assert forward.keys() <= shards and reverse == incidence(forward)
    assert forward[SHARD] == [KEY] and reverse['19,30'] == [SHARD]
    census = (len(shards), len(shards)-len(forward), len(forward), len(reverse),
              sum(len(x) == 1 for x in forward.values()), sum(map(len, forward.values())))
    assert census == tuple(ledger[k] for k in ('TotalShards', 'ClosedShards', 'OpenShards',
                                              'DistinctKeys', 'SingletonShards', 'ShardKeyEdges'))
    assert census == (3072, 3042, 30, 37, 24, 40)
    return dict(shard=SHARD, key=KEY, mode='divisor', root_actual_fit=fit, root_actual_tail=a,
                root_actual_removals=stages, shard_remaining=[KEY], census=census,
                cold_replayed=['Teichmuller', 'Session20261126/Tree19x92.json.gz'],
                inherited=['EveningMerge/Audit.json', 'NightMerge/Audit.json'])


if __name__ == '__main__':
    print(json.dumps(replay(), sort_keys=True))
