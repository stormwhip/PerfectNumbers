"""Cold bind h42 only, from LocalFrontier to the exact surviving leaf paths."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from math import prod
from pathlib import Path
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
P19 = HERE.parents[1]
C = P19 / 'Continuation'
F = C / 'F'
ROUND10 = P19.parent / 'CounterexampleGuidedTheoremDiscovery' / 'Round10'
CELL = [12, 42]
NEW = 'Dec06/F12/H42Replay.py'
FLAGS = ['-I', '-S', '-B', '-X', 'int_max_str_digits=0']


def load(p):
    return json.loads(p.read_bytes())


def run(path, *args):
    t = perf_counter()
    z = subprocess.run([sys.executable, *FLAGS, str(path), *map(str, args)],
                       check=True, capture_output=True, text=True)
    return json.loads(z.stdout), perf_counter() - t


def decic():
    """New full child-axis cover, independent of the historic checkpoint binder."""
    sys.path.insert(0, str(F))
    from H42TenUpper import K
    from H26Nested import F as OUTPUTS
    p, q = 2879327920921, 854308671269
    K.H.setup()
    r = K.seed(42)
    assert p == K.H.F.P and 10 in K.H.F.E.split(r, p)
    r[p] = 10
    K.Z.exact_split(r, q, K.H.F.E.split(r, q))
    assert 10 in K.H.F.E.split(r, q)
    r[q] = 10
    scope = [*CELL, p, 10, q, 10]
    fs = OUTPUTS[10]
    old = K.H.O.owner_registry()
    reg = K.H.registry((F / 'H26Primes.json',))
    K.H.O.owner_registry = lambda: lambda v: old(v) or reg(v)
    t = fs[-1]
    assert all(K.H.O.owner_registry()(v) for v in fs)
    assert prod(fs) == K.H.F.R.C.sigma(q, 10)
    ax = K.Z.exact_split(r, t, [1, 2])
    hints = (*K.H.F.HINTS, 11, 2663, q, *fs)
    leaves = [K.Z.close_leaf({**r, t: e}, [*scope, t, e], hints) for e in ax['spectrum']]
    z = dict(scope=scope, split=ax, leaves=leaves, closed=True)
    cover(z, scope)
    return z


def cover(z, scope):
    assert z['scope'] == scope and z['closed'] is True
    if 'split' in z:
        children(z, scope, z['split']['spectrum'])


def children(z, scope, exponents):
    assert z['scope'] == scope
    ax = z['split']
    assert ax['spectrum'] == sorted(set(ax['spectrum']))
    assert ax['first_unaffordable'] > max(ax['spectrum'])
    assert len(exponents) == len(z['leaves']) and set(exponents) <= set(ax['spectrum'])
    for e, kid in zip(exponents, z['leaves']):
        cover(kid, [*scope, ax['owner'], e])


def mark(node, cuts, proof=None):
    assert len(cuts) == len(set(cuts)) and set(cuts) <= set(node['open'])
    assert not set(node['closed']) & set(node['open'])
    node['open'] = sorted(set(node['open']) - set(cuts))
    node['closed'] = sorted([*node['closed'], *cuts])
    if proof:
        node['proofs'].append(proof)


def attach(node, e, scope, z, field, proof):
    key = f'owner={e}'
    assert e in node['open'] and key not in node
    cs = z[field]
    children(z, scope, cs)
    ax = z['split']
    remain = sorted(set(ax['spectrum']) - set(cs))
    assert remain == z['remaining']
    node[key] = dict(owner=str(ax['owner']), open=remain, closed=cs,
                     tail=ax['first_unaffordable'], proofs=[proof])
    return node[key]


def paths(node, scope):
    assert set(node['closed']).isdisjoint(node['open'])
    for e in node['open']:
        path = [*scope, int(node['owner']), e]
        if (kid := node.get(f'owner={e}')) is not None:
            yield from paths(kid, path)
        else:
            yield path


def proof(name):
    return 'Continuation/F/' + name + '.py'


def bind(frontier=None, workers=3, timings=None):
    """Return a fresh h42 axis tree. Does not alter the source frontier."""
    assert __debug__
    src = load(P19 / 'LocalFrontier.json') if frontier is None else frontier
    assert src['key'] == [19, 30] and src['status'] == 'OPEN'
    assert src['seconds_remaining']['12'] == [2, 4, 6, 8, 10, 30, 40, 42]
    d = deepcopy(src['refined_cells']['12,42'])
    canonical = load(P19 / 'LocalFrontier.json')['refined_cells']['12,42']
    assert d == canonical
    p = int(d['owner'])
    jobs = {
        'fourth': (F / 'H42FourthPowerEnd.py',), 'square_upper': (F / 'H42SquareUpper.py',),
        'square_six': (F / 'H42SquareSix.py',), 'double': (F / 'H42DoubleTails.py',),
        'ten': (F / 'H42TenUpper.py',), 'double_six': (F / 'H42DoubleSixCover.py',),
        'double_delta': (F / 'H42DoubleUpperDelta.py',), 'ten_delta': (F / 'H42TenUpperDelta.py',),
        'triple': (F / 'H42TripleSquareCut.py',), 'euler_ten': (F / 'H42EulerTenReturn.py',),
        'euler_22': (F / 'H42EulerTripleSquare.py',),
        'round10': (ROUND10 / 'NineteenThirtyReturn.py', '--check'),
        'decic': (Path(__file__).resolve(), '--decic'),
        'fifth': (HERE / 'H42Fresh.py', 'fifth'),
        'sextic': (HERE / 'H42Fresh.py', 'sextic'),
        'eighth': (HERE / 'H42Fresh.py', 'eighth'),
        'double-eighth': (HERE / 'H42Fresh.py', 'double-eighth'),
        'quartic': (HERE / 'H42Fresh.py', 'quartic'),
        'deep-cut': (HERE / 'H42Fresh.py', 'deep-cut'),
        'forests': (HERE / 'H42Forest.py',),
        'euler-low-cut': (HERE / 'H42Fresh.py', 'euler-low-cut'),
    }
    jobs['ten-square-cut'] = (HERE / 'H42Fresh.py', 'ten-square-cut')
    jobs.update({('middle', e): (F / 'H42SquareMiddle.py', e) for e in [8, 10, 12]})
    jobs.update({('euler', *es): (F / 'H42EulerReturns.py', *es)
                 for es in [(6,), (8,), (2, 4), (2, 6)]})
    with ThreadPoolExecutor(max_workers=workers) as pool:
        checks = {key: pool.submit(run, *argv) for key, argv in jobs.items()}
        def get(key):
            z, seconds = checks[key].result()
            if timings is not None:
                timings[str(key)] = round(seconds, 3)
            return z

        def expect(checkpoint):
            assert d == load(C / ('H42' + checkpoint + 'Checkpoint.json')), checkpoint

        # BindH42Returns starts on the canonical frozen nested Euler scope.
        b = d['owner=1']
        a = b['owner=2']
        c = a['owner=2']
        assert d['open'] == [1, 2, 10] and b['open'] == [2]
        assert a['open'] == [2, 6, 8, 10] and c['open'] == [2, 4, 6]
        base = [*CELL, p, 1, int(b['owner']), 2, int(a['owner'])]
        for es in [(6,), (8,), (2, 2), (2, 4), (2, 6), (10,)]:
            scope = [*base, es[0]] + ([int(c['owner']), es[1]] if len(es) == 2 else [])
            key = {(2, 2): 'euler_22', (10,): 'euler_ten'}.get(es, ('euler', *es))
            cover(get(key), scope)
        del d['owner=1']
        mark(d, [1], 'Continuation/BindH42Returns.py')

        base = [*CELL, p, 2]
        a = attach(d, 2, base, get('square_upper'), 'closed', proof('H42SquareUpper'))
        expect('Square')
        q = int(a['owner'])
        z = get('square_six')
        assert z['split']['owner'] == q and z['split']['spectrum'] == sorted(a['open'] + a['closed'])
        assert z['split']['first_unaffordable'] == a['tail'] and z['excluded'] == [6, 14]
        children(z, base, z['excluded'])
        mark(a, z['excluded'], proof('H42SquareSix'))
        expect('SquareSix')
        for e in [8, 10, 12]:
            cover(get(('middle', e)), [*base, q, e])
        mark(a, [8, 10, 12], proof('H42SquareMiddle'))
        expect('SquareMiddle')
        base2 = [*base, q, 2]
        b = attach(a, 2, base2, get('double'), 'closed', proof('H42DoubleTails'))
        base10 = [*CELL, p, 10]
        c = attach(d, 10, base10, get('ten'), 'closed', proof('H42TenUpper'))
        expect('TwoAxes')
        u, v = int(b['owner']), int(c['owner'])
        cover(get('double_six'), [*base2, u, 6])
        mark(b, [6], proof('H42DoubleSixCover'))
        for axis, scope, key, file in [(b, base2, 'double_delta', 'H42DoubleUpperDelta'),
                                       (c, base10, 'ten_delta', 'H42TenUpperDelta')]:
            z = get(key)
            assert z['scope'] == scope and z['owner'] == int(axis['owner'])
            assert [w['scope'] for w in z['leaves']] == [[*scope, z['owner'], e] for e in z['closed']]
            for w in z['leaves']:
                cover(w, w['scope'])
            mark(axis, z['closed'], proof(file))
        expect('LowDelta')
        base3 = [*base2, u, 2]
        x = attach(b, 2, base3, get('triple'), 'excluded', proof('H42TripleSquareCut'))
        expect('Triple')
        cover(get('fourth'), [*base3, int(x['owner']), 2])
        mark(x, [2], proof('H42FourthPowerEnd'))
        expect('Fourth')
        z = get('round10')
        exact = [w['scope'] for w in z['closed_exact_leaves']]
        assert z['key'] == [19, 30] and z['cell'] == CELL and not z['whole_cell_closed']
        assert exact == [[*base10, v, e] for e in [1, 5]] + [[*base2, u, 9], [*base10, v, 9]]
        label = '../CounterexampleGuidedTheoremDiscovery/Round10/NineteenThirtyReturn.py'
        mark(c, [1, 5, 9], label)
        mark(b, [9], label)
        assert c['open'] == z['remaining_under_primary_ten']
        assert b['open'] == z['remaining_under_third_owner_after_two_squares']
        cover(get('decic'), [*base10, v, 10])
        mark(c, [10], NEW)
        cover(get('fifth'), [*base2, u, 5])
        mark(b, [5], 'Dec06/F12/H42Fresh.py:fifth')
        for e, mode in [(4, 'quartic'), (6, 'sextic'), (8, 'eighth')]:
            cover(get(mode), [*base10, v, e])
            mark(c, [e], 'Dec06/F12/H42Fresh.py:' + mode)
        cover(get('double-eighth'), [*base2, u, 8])
        mark(b, [8], 'Dec06/F12/H42Fresh.py:double-eighth')
        cover(get('deep-cut'), [*base3, int(x['owner']), 6])
        mark(x, [6], 'Dec06/F12/H42Fresh.py:deep-cut')
        assert not x['open']
        b['proofs'].extend(x['proofs'])
        del b['owner=2']
        mark(b, [2], 'Dec06/F12/H42Replay.py')
        name = 'euler-low-cut'
        es = [*base2, u, 1]
        el = attach(b, 1, es, get(name), 'excluded', 'Dec06/F12/H42Fresh.py:' + name)
        assert el['open'] == [2]
        f = get('forests')
        leaves = {tuple(z['scope']): z for z in f['leaves']}
        assert len(leaves) == 33
        def close_path(scope):
            cover(leaves.pop(tuple(scope)), scope)
        close_path([*es, int(el['owner']), 2])
        close_path([*base2, u, 10])
        close_path([*base2, u, 12])
        b['proofs'].extend(el['proofs'])
        del b['owner=1']
        mark(b, [1, 10, 12], 'Dec06/F12/H42Forest.py')
        assert not b['open'] and a['open'] == [2]
        a['proofs'].extend(b['proofs'])
        del a['owner=2']
        mark(a, [2], NEW)
        assert not a['open'] and c['open'] == [2]
        name = 'ten-square-cut'
        z = get(name)
        s10 = [*base10, v, 2]
        assert not z['closed'] and z['remaining'] == [2, 4, 6, 8, 10, 12]
        j = attach(c, 2, s10, z, 'excluded', 'Dec06/F12/H42Fresh.py:' + name)
        for e in j['open']:
            scope = [*s10, int(j['owner']), e]
            if e != 2:
                close_path(scope)
                continue
            ax = f['square_subaxis']
            assert ax['scope'] == scope
            for g in ax['spectrum']:
                sub = [*scope, ax['owner'], g]
                if g != 6:
                    close_path(sub)
                    continue
                ax2 = f['square_subsubaxis']
                assert ax2['scope'] == sub
                for h in ax2['spectrum']:
                    close_path([*sub, ax2['owner'], h])
        assert not leaves
        c['proofs'].extend([*j['proofs'], 'Dec06/F12/H42Forest.py'])
        del c['owner=2']
        mark(c, [2], NEW)
        assert not c['open'] and d['open'] == [2, 10]
        d['proofs'].extend([*a['proofs'], *c['proofs']])
        del d['owner=2'], d['owner=10']
        mark(d, [2, 10], NEW)
        assert not list(paths(d, CELL))
    return d


if __name__ == '__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--decic', action='store_true')
    ap.add_argument('--workers', type=int, default=3)
    opts = ap.parse_args()
    if opts.decic:
        print(json.dumps(decic(), sort_keys=True))
    else:
        timings = {}
        t = perf_counter()
        axis = bind(workers=opts.workers, timings=timings)
        print(json.dumps(dict(key=[19, 30], scope=CELL, whole_closed=not axis['open'],
                              live_scopes=list(paths(axis, CELL)), axis=axis,
                              check_seconds=timings, elapsed_seconds=round(perf_counter() - t, 3)), sort_keys=True))
