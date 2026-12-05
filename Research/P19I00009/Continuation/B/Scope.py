"""Standalone f12 frontier identity; no invocation of the aggregate verifier."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
P19 = HERE.parents[1]
HIST = P19 / 'B'
sys.path.insert(0, str(HIST))
from Domain import BASE, E, O, R, heights, registry, seed
from H70Lower import SPLIT

LIVE = (2, 4, 6, 8, 10, 12, 14, 16, 18, 22, 24, 26, 28, 30, 32,
        34, 36, 38, 40, 42, 44, 48, 50, 52, 54, 58, 60, 64, 66, 70)
H70 = {10: (1, 2, 4, 5, 6, 8, 9, 10, 12, 14, 16), 12: (2, 4, 6, 8, 10)}
H38_PARENT = '3ef2bb09e8cfdbc8151dbaa1648f7b04a6ff3d739535741ca2870feae5be81aa'
H38_EXPORT = 'c7fd0561cc88c4af848cd8362129c1da4730a057fdfa666043902ba3417e73f3'


def domain():
    assert __debug__
    hist = json.loads((P19 / 'Coverage.json').read_bytes())
    assert tuple(hist['seconds_remaining']['12']) == LIVE
    assert sorted(set(heights()) - set(LIVE)) == [72, 78]
    assert {tuple(x['scope']) for x in hist['new_exact_grafts'] if x.get('open') == 0} >= {(12, 72), (12, 78)}
    return LIVE


def h70_rows():
    # The frozen complement is used for scheduling; each proposed exclusion
    # separately authenticates its exact mandatory-owner splits from seed(70).
    rows = seed(70)
    prior = json.loads((HIST / 'Packets/H70Lower.json').read_bytes())
    assert set(H70) == {10, 12}
    for a, live in H70.items():
        q = SPLIT[a]
        before = {**rows, BASE[1]:a}
        es = E.split(before, q)
        rec = prior[str(a)]
        assert rec['owner'] == q and rec['spectrum'] == es and a in E.split(rows, BASE[1])
        assert set(es) - set(rec['closed']) - ({12,14} if a == 12 else set()) == set(live)
        for b in live:
            yield (a, b), {**before, q:b}


def h38_frozen():
    # This is a pinned discovery seed. A claim additionally binds it to a cold
    # replay of the historical producer, not merely to its hash.
    raw = gzip.decompress((P19 / 'E/H38Open22.json.gz').read_bytes())
    assert sha256(raw).hexdigest() == H38_EXPORT
    d = json.loads(raw)
    assert d['graft_sha256'] == H38_PARENT and d['after'] == [27895,22]
    for x in d['frontier']:
        rows, bans = {}, []
        for line in x['seed'].splitlines()[2:]:
            fields = line.split()
            if fields[0] == 'exact':
                q,e = map(int, fields[1:]); rows[q] = e
            elif fields[0] == 'ban':
                bans.append(int(fields[1]))
            else:
                raise ValueError(fields)
        assert x['seed'].splitlines()[:2]==['V22SEED1','bound 2400']
        assert all(rows[p] == e for p,e in seed(38).items())
        yield x, rows, tuple(bans)


if __name__ == '__main__':
    O.owner_registry = registry
    print(json.dumps({'domain':domain(),'h70':[ab for ab,_ in h70_rows()],
                      'h38':[x['row'] for x,_,_ in h38_frozen()]}))
