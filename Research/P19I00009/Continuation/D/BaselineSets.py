"""Audit ledger and published exact cover identities, not leaf arithmetic."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

P19 = Path(__file__).resolve().parents[2]
RESEARCH = P19.parent
KEY = (19, 30)
SHARD = 'P19_I00009'


def load(path):
    return json.loads(path.read_bytes())


def ledger(path):
    data = load(path)
    keymap, shardmap = data['KeyToShards'], data['ShardRemainders']
    k_edges = {(s, *map(int, k.split(','))) for k, ss in keymap.items() for s in ss}
    s_edges = {(s, *k) for s, ks in shardmap.items() for k in ks}
    assert k_edges == s_edges and all(shardmap.values()) and all(keymap.values())
    assert sum(map(len, keymap.values())) == sum(map(len, shardmap.values())) == len(k_edges)
    counts = (len(shardmap), len(keymap), sum(len(ks) == 1 for ks in shardmap.values()), len(s_edges))
    assert counts == tuple(data[k] for k in ('OpenShards', 'DistinctKeys', 'SingletonShards', 'ShardKeyEdges'))
    assert data['ClosedShards'] + len(shardmap) == data['TotalShards'] == 3072
    assert data['GlobalStatus'] == 'INCOMPLETE_FRONTIER'
    return data, counts, s_edges


def cells(axes):
    assert all(len(hs) == len(set(hs)) and hs for hs in axes.values())
    return {(int(f), h) for f, heights in axes.items() for h in heights}


def triples(doc, field):
    rows = doc[field]
    r = set(map(tuple, rows))
    assert len(r) == len(rows)
    return r


def main():
    assert __debug__
    path = RESEARCH / 'P19I00006/OpenFrontier.json'
    data, counts, edges = ledger(path)
    assert (data['ClosedShards'], *counts) == (3042, 30, 37, 24, 40)
    assert data['KeyToShards']['19,30'] == [SHARD] and data['ShardRemainders'][SHARD] == [list(KEY)]
    _, _, old_edges = ledger(RESEARCH / 'P7I00007/OpenFrontier.json')
    assert old_edges - edges == {('P19_I00006', 19, 18)} and not edges - old_edges

    base = load(P19 / 'G/SecondBaseline.json')
    current = load(P19 / 'Coverage.json')
    assert len(base['first_domain']) == 23 and base['first_tail'] == 62
    assert base['first_domain'] == current['first_domain']
    assert base['firsts'] == current['firsts_remaining'] == [2, 12, 18]
    assert current['status'] == 'OPEN' and current['key'] == list(KEY)
    b, c = cells(base['seconds']), cells(current['seconds_remaining'])
    delta = {(12, 72), (12, 78), (18, 9), (18, 13), (18, 32), (18, 34), (18, 48)}
    assert c == b - delta and delta <= b
    assert Counter(f for f, _ in b) == {2: 1, 12: 32, 18: 20}
    assert Counter(f for f, _ in c) == {2: 1, 12: 30, 18: 15}
    assert current['seconds_remaining']['2'] == [6]
    assert {tuple(g['scope']) for g in current['new_exact_grafts'] if len(g['scope']) == 2 and g['open'] == 0} == delta

    h6_base = load(P19 / 'BaselineH6.json')
    h6_old = triples(h6_base, 'h6_triples')
    assert h6_old == triples(load(P19 / 'G/H6Baseline.json'), 'h6_triples')
    h6_now = triples(current, 'h6_triples_remaining')
    dead = {(2, 719850697, i) for i in (10, 40, 42)} | {(16, 187304926621, i) for i in (16, 18)} | {(22, 47, 16)}
    assert dead <= h6_old and h6_now == h6_old - dead
    assert Counter(a for a, _, _ in h6_old) == {2: 14, 16: 2, 22: 7}
    assert Counter(a for a, _, _ in h6_now) == {2: 11, 22: 6}
    assert current['h6_anchor16_v137_remaining'] == {'16': [], '18': []}
    A = 43534329360652033
    T = (19**31 - 1) // 18
    S = (T*T + T + 1)
    q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
    assert S % q2 == 0 and sum(q2**j for j in range(7)) % A == 0
    assert all(sum(A**j for j in range(a + 1)) % r == 0 for a, r, _ in h6_old)

    print(json.dumps({'verification': 'published-set audit; not leaf replay', 'status': 'OPEN', 'key': KEY,
                      'shard': SHARD, 'ledger_sha256_lf': sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                      'ledger_closed': data['ClosedShards'], 'ledger_counts': counts,
                      'seconds': [len(b), len(c)], 'removed_seconds': sorted(delta),
                      'h6_triples': [len(h6_old), len(h6_now)], 'removed_h6_triples': sorted(dead)}, indent=2))


if __name__ == '__main__':
    main()
