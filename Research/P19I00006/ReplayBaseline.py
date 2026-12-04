"""Read-only replay of canonical P19_I00006 and its exact (19,18) baseline."""
import csv
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from math import gcd, isqrt
from pathlib import Path
import sys

R = Path(__file__).resolve().parents[1]
COMMIT = 'aea258fc758929896ef5305cc2eacf5fca03d5a2'
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
SHARD, KEY, B = 'P19_I00006', (19, 18), 10**2400
Q = 109912203092239643840221
LOW = 'Dec04Frontier2400/LowKeys/'
AUDIT = 'TeichmullerValuation/Audit2400.json'
GEMINI = 'TeichmullerValuation/GeminiBatchAudit2400.json'
CATALOG = 'FermatRootValuation/Results.csv'
FRONTIER = 'P7I00007/OpenFrontier.json'
CLOSED = (14, 21, 29, 32, 34, 41, 44, 45, 46, 48, 49, 50)
OPEN = (1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 16, 17, 18, 20, 22, 24,
        25, 26, 28, 30, 33, 36, 37, 38, 40, 42)
PINS = {
    CATALOG: '316f7da065497b4a4b69801f9bbe59816dbe634a90ba550804f03c8e9b4a0ea4',
    AUDIT: '478da30b526237e24ba962de157632efeebeaffa0308568df3c432be4cfba8d0',
    GEMINI: 'f46c31d87ff77cb4146d6056356326867f62ceffc16da7e69c7825d77424ab8c',
    'EveningMerge/Audit.json': '3b2f4f0ca434f011e527009ffd773475084a8d81148133fa1edf04cc1611afd1',
    'NightMerge/Audit.json': '3efc593b3950340cee799f0be02ee19be4c1c1caf1b8f501eefb3021dcb5d902',
    'Nov25/Delta.json': '36d731e1b0584a94a00cd2321f6349dccf6e93ac514a273cadf7aa9694cfea32',
    'Midday/Delta.json': '39bf18fbe8650afa1f198f78fdcb1e5d6dbbb16c71a75f86e374b4800795a129',
    'Session20261126/Delta.json': 'ff47c354d6e5c47f6daff26bdd37b3b2922ff1cfcc0ce6af91487432f9a0c4e2',
    'FinalSprint/Delta.json': 'ba1775dc1848c11b06395247d9d09a3c121f126514d552ea9dd3582bc1cd40dc',
    FRONTIER: '7fc7f4e28d5ecd0c77893202479f54ae2ffae49db057cd5ee2f5cc756a407ea4',
    LOW + 'Registry.json': '5dc20f160216720cb857b5cad0f45493ba2b6a2dcfd5a0ecf531b3e63a2bdbaa',
    LOW + 'Receipt.jsonl': '3ff00e0aadcf1260addcb1289b589511ece6401f401ea158a6ed1e229c883b86',
}
CERTS = {
    14: 'd7cf7d3c336430522afcd3b26c5e240dea45ba957a46818c2629faeb0d674d6b',
    21: '4426829053052d3cf4b4acf732e670857431eb21370315a24eea32eadcfd9400',
    29: 'd7cf7d3c336430522afcd3b26c5e240dea45ba957a46818c2629faeb0d674d6b',
    32: '3bd064784d2784a7d88651561bc0d99a2cadd40b166b5e313dda2de28a8f60e8',
    34: '1a328e0daf3916df68d27bec50c97acae25e817ff60b9d5a5e64bf3bde18d998',
    41: 'a8e9908c8b14f59a23ebba54901ef829c093ea2bf58de1a6789ec5c7692d24ee',
    44: 'd7cf7d3c336430522afcd3b26c5e240dea45ba957a46818c2629faeb0d674d6b',
    45: '966cf3cfa0cad5edb899fc2784bac3997ea875f819715584adf6c9e719632218',
    46: '3459a53a72216705db2f9ad8ce86ca2cda8888cf52c037535cb4a49a2c47af9d',
    48: 'd31257a3f7d698e493833b975d562f9e8c296c62be4af484b44b8e74d8302eb2',
    49: 'da0e5478798586f4e3d7da2f016b0b0dd7539a72521aef37ed42eea7a5537b88',
    50: '00668aaaab9ccd64a80bedbad4b66adfaed65d7a7522b4572cdfae8056f2c1c4',
}


def pinned(path, digest=None):
    raw = (R / path).read_bytes()
    if not path.endswith('.gz'):
        raw = raw.replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == (PINS[path] if digest is None else digest), path
    return raw


def load(path):
    return json.loads(pinned(path))


def sigma(p, exponent):
    return (p**(exponent + 1) - 1) // (p - 1)


def catalog():
    actual = [(row['shard'], int(row['p']), int(row['d']), row['mode'])
              for row in csv.DictReader(StringIO(pinned(CATALOG).decode('ascii')))]
    expected = []
    for p in ORDER:
        cap, x = 0, 1
        while x * p <= B:
            cap, x = cap + 1, x * p
        opts = [(1, 'exact')] if p % 4 == 1 else []
        start = 3
        if p == 7:
            opts += [(2, 'exact'), (8, 'divisor')]
            start = 5
        elif p == 3:
            opts += [(2, 'exact'), (4, 'exact'), (8, 'divisor'),
                     (14, 'divisor'), (24, 'divisor')]
            start = 7
        opts.extend((m - 1, 'divisor') for m in range(start, cap + 2, 2)
                    if all(m % d for d in range(3, isqrt(m) + 1, 2)))
        expected.extend((f'P{p}_I{i:05d}', p, d, mode)
                        for i, (d, mode) in enumerate(opts))
    assert actual == expected and len(actual) == 3072
    assert actual[6] == (SHARD, *KEY, 'divisor')
    assert ORDER[0] == 19 and sum(p == 19 for _, p, _, _ in actual) == 287
    return {s for s, _, _, _ in actual}


def shard_history():
    from VerifyTeichmullerValuation2400 import Profile, check_lemmas, forbidden, verify_even_exponent
    from VerifyGeminiExponents2400 import replay
    from TreeCheck import verify as verify_tree

    manifest, = (r for r in load(AUDIT)['open_manifest'] if r['id'] == SHARD)
    assert manifest == dict(root=19, index=6, count=287, exponent=18, exact=False, id=SHARD)
    fit, e = set(), 18
    while 19**e * sigma(19, e) <= B:
        fit.add(e)
        e += 38
    assert len(fit) == 25 and e == 968
    assert check_lemmas(19) and forbidden(19) == ()
    profile = Profile(19)
    rem = {a for a in fit if not verify_even_exponent(19, a, profile)[0]}
    stages = {'Teichmuller': sorted(fit - rem)}
    assert stages['Teichmuller'] == [778, 816, 854, 892, 930]
    gemini = rem & {a for p, a in load(GEMINI)['verified_exponents'] if p == 19}
    assert gemini == {740}
    with redirect_stdout(sys.stderr):
        assert replay([(19, 740)]) == [(19, 740)]
    rem -= gemini
    stages['Gemini'] = sorted(gemini)
    steps = [
        ('EveningMerge/Audit.json', 'accepted_actuals', [626, 664, 702]),
        ('NightMerge/Audit.json', 'new_actuals', [132, 170, 208, 246, 284, 322,
                                              398, 436, 474, 512, 550, 588]),
        ('Nov25/Delta.json', 'new_actuals', [360]),
        ('Midday/Delta.json', 'new_actuals', [94]),
        ('Session20261126/Delta.json', 'new_actuals', [56]),
        ('FinalSprint/Delta.json', 'new_actuals', []),
    ]
    for path, field, expected in steps:
        ledger = load(path)
        hits = rem & {a for p, a in ledger[field] if p == 19}
        assert sorted(hits) == expected, path
        rem -= hits
        row, = (r for r in ledger['remaining_shards'] if r['id'] == SHARD)
        assert all(row[k] == v for k, v in manifest.items())
        assert row['remaining_actuals'] == sorted(rem), path
        stages[path] = expected
        if expected == [56]:
            record, = (r for r in ledger['proofs'] if r['seed'] == [19, 56])
            assert record['packet'] == 'Tree19x56.json.gz' and record['actuals'] == [56]
            tree = 'Session20261126/' + record['packet']
            pinned(tree, record['sha256'])
            p, a, (leaves, splits, _) = verify_tree(R / tree)
            assert (p, a, leaves, splits) == (19, 56, 60, 2)
            print('19 56 proved (60 forest leaves, 2 splits)', file=sys.stderr)
    assert rem == {18}
    return stages


def check_projection(shards):
    f = load(FRONTIER)
    rem, reverse = f['ShardRemainders'], defaultdict(list)
    assert rem.keys() <= shards
    for shard, keys in rem.items():
        assert keys and len(keys) == len(set(map(tuple, keys)))
        for p, a in keys:
            reverse[f'{p},{a}'].append(shard)
    assert {k: sorted(v) for k, v in reverse.items()} == f['KeyToShards']
    assert rem[SHARD] == [list(KEY)] and reverse['19,18'] == [SHARD]
    census = (len(shards) - len(rem), len(rem), len(reverse),
              sum(len(v) == 1 for v in rem.values()), sum(map(len, rem.values())))
    assert census == tuple(f[k] for k in ('ClosedShards', 'OpenShards', 'DistinctKeys',
                                          'SingletonShards', 'ShardKeyEdges'))
    assert census == (3041, 31, 38, 25, 41)
    assert [s for s, keys in rem.items() if set(map(tuple, keys)) == {KEY}] == [SHARD]
    return census


def first_domain():
    assert sigma(19, 18) == Q and Q % 4 == 1 and gcd(19, Q) == 1
    cuts = defaultdict(list)
    f = 1
    while (x := 19**18 * Q**f) <= B:
        if f % 2 and f % 4 != 1:
            why = 'parity'
        else:
            s = Q * sigma(Q, f)
            assert (s & -s) == 1 + f % 2
            odd = s // (1 + f % 2)
            residual = odd // gcd(odd, x)
            if gcd(residual, x) > 1:
                why = 'fixed_oversupply'
            elif s > 2*x:
                why = 'abundance'
            elif x * residual > B:
                why = 'size'
            else:
                why = 'live'
        cuts[why].append(f)
        f += 1
    assert f == 104 and cuts['parity'] == list(range(3, 104, 4))
    assert {k: len(v) for k, v in cuts.items()} == {'live': 38, 'parity': 26, 'size': 39}
    return cuts, f


def check_first_history(domain):
    from BigPrime import load_registry
    from Verify import verify_summary

    pinned(LOW + 'Registry.json')
    registry = load_registry(R / LOW / 'Registry.json')
    assert registry(19) and registry(Q)
    records = [json.loads(line) for line in pinned(LOW + 'Receipt.jsonl').splitlines()]
    relevant = [r for r in records if r.get('key') == list(KEY)]
    old = {r['f']: r for r in relevant if 'f' in r}
    last, = (r for r in relevant if 'domain' in r)
    paths = (R / LOW / 'Certificates').glob('P19*.v22')
    assert set(p.name for p in paths) == {f'P19f{f}.v22' for f in CERTS}
    assert tuple(sorted(CERTS)) == CLOSED and set(old) == set(CLOSED)
    assert len(relevant) == len(CLOSED) + 1
    witnesses = {}
    for f, digest in CERTS.items():
        assert f in domain
        seed = f'V22SEED1\nbound 2400\nexact 19 18\nexact {Q} {f}\n'
        text = pinned(LOW + f'Certificates/P19f{f}.v22', digest).decode('ascii')
        proof = verify_summary(seed, text, registry=registry)
        assert proof.proved and proof.open_leaves == 0 and proof.closed_leaves > 0
        assert old[f] == dict(key=list(KEY), f=f, proved=True, closed_leaves=proof.closed_leaves,
                              open_leaves=0, operators=proof.operators)
        witnesses[f] = proof.closed_leaves
    assert tuple(sorted(set(domain) - set(witnesses))) == OPEN
    assert sum(f % 2 for f in OPEN) == 8 and len(OPEN) == 26
    assert last == dict(key=list(KEY), domain=domain, strict_tail=104,
                        new=list(CLOSED), open=list(OPEN))
    return witnesses


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    sys.path[:0] = [str(R / name) for name in ('ProofTreeV22', 'TeichmullerValuation', 'Session20261126')]
    census = check_projection(catalog())
    stages = shard_history()
    cuts, tail = first_domain()
    witnesses = check_first_history(cuts['live'])
    print(json.dumps(dict(baseline_commit=COMMIT, shard=SHARD, shard_mode='divisor',
                          root_actual_tail=968, root_actual_removals=stages,
                          shard_remaining=[list(KEY)], census=census,
                          key=KEY, canonical_bans=[], pivot=Q, strict_tail=tail,
                          domain=cuts['live'], parity=cuts['parity'], size=cuts['size'],
                          historical=witnesses, open=OPEN, key_closed=False, shard_closed=False)))


if __name__ == '__main__':
    main()
