"""Cold replay of exact h6 searches; optional graduation retains only fully closed cells."""
import argparse
from functools import cache
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Scope import HERE, ROOT, PAIRED, V, BASE, cases, packet
from BigPrime import PrimeRegistry
sys.path.insert(0, str(ROOT / 'LeadCells'))
from H6LocalBans import run as replay_bans

W = HERE / 'Work'
P = HERE / 'Closed.json.gz'


def local_seed(s):
    _, st = V._seed(s, BASE)
    return s + 'ban 5\n' + ('ban 7\n' if V._arithmetic(st).sigma % 27 == 0 else '')


def registries(pool):
    used = set()
    @cache
    def reg(p):
        if BASE(p):
            return True
        k = str(p)
        if k in pool and PrimeRegistry({k: pool[k]})(p):
            used.add(k)
            return True
        return False
    return reg, used


def replay(tags, promote, only, closed_only):
    assert __debug__ and replay_bans()['whole_h6_forbids'] == 5
    prior = packet(P) if P.exists() else {'rows': {}, 'ecpp': {}}
    pool = prior['ecpp'].copy()
    if tags and (W / 'HistoricalRegistry.json').exists():
        pool.update(json.loads((W / 'HistoricalRegistry.json').read_bytes()))
    reg, _ = registries(pool)
    final = {}
    for name, s, depth in cases():
        seed = local_seed(s)
        if name in prior['rows']:
            t = prior['rows'][name]
            r = V.verify_summary(seed, t, registry=reg, depth_limit=256-depth, collect_open=False)
            assert r.proved and not r.open_leaves
            print(json.dumps(dict(case=name, tag='packet', closed=r.closed_leaves, open=r.open_leaves,
                                  sha256=sha256(t.encode()).hexdigest())), flush=True)
            final[name] = t
        for tag in tags if not only or name in only else ():
            p = W / f'{name}.{tag}.v22'
            if not p.exists():
                continue
            t = p.read_text()
            if closed_only and 'open' in t.splitlines():
                continue
            try:
                r = V.verify_summary(seed, t, registry=reg, depth_limit=256-depth, collect_open=False)
            except ValueError as e:
                print(json.dumps(dict(case=name, tag=tag, rejected=str(e))), flush=True)
                continue
            print(json.dumps(dict(case=name, tag=tag, closed=r.closed_leaves, open=r.open_leaves,
                                  sha256=sha256(t.encode()).hexdigest())), flush=True)
            if r.proved and not r.open_leaves and (name not in final or len(t) < len(final[name])):
                final[name] = t
    assert set(prior['rows']) <= set(final)
    if promote and final:
        slim_reg, used = registries(pool)
        for name, s, depth in cases():
            if name in final:
                r = V.verify_summary(local_seed(s), final[name], registry=slim_reg,
                                     depth_limit=256-depth, collect_open=False)
                assert r.proved and not r.open_leaves
        obj = {'rows': final, 'ecpp': {p: pool[p] for p in sorted(used)}}
        P.write_bytes(gzip.compress(json.dumps(obj, separators=(',', ':')).encode(), mtime=0))
    return sorted(final)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tags', nargs='*')
    cli.add_argument('--promote', action='store_true')
    cli.add_argument('--closed-only', action='store_true', help='skip raw trees with open leaves')
    cli.add_argument('--case', action='append', default=[], help='restrict candidate discovery, not cold replay')
    args = cli.parse_args()
    print(json.dumps({'closed_cells_or_137_children': replay(args.tags, args.promote, args.case, args.closed_only)}))
