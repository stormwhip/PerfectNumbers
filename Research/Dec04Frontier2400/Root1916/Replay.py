"""Offline, exact (19,16) first-fiber replay. No factoring tools required."""
import argparse
import json
from math import gcd
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R/'ProofTreeV22'), str(R/'Night2400')]
from BigPrime import prime64, load_registry
import Verify
from VerifyFibers import C, live

P, E = 19, 16
SMALL, LARGE = 3044803, 99995282631947
B = 10**2400


def sigma(q, f):
    return (q**(f+1)-1)//(q-1)


def domain(q):
    assert q in (SMALL,LARGE) and all(prime64(p) and p%4==3 for p in (SMALL,LARGE))
    A = sigma(P,E)
    assert A == SMALL*LARGE and A%q**2
    parent = C.State([(P,E)])
    legal, stock = [], []
    f = 1
    while P**E*(A//q)*q**f <= B:
        x = P**E*q**f
        t = A*sigma(q,f)
        if f%2 == 0 and t%P**(E+1) and t%q**(f+1) and t <= 2*x:
            if x*(t//gcd(x,t)) <= B:
                legal.append(f)
        rows = [(P,E),(q,f)]
        if parent.possible(q,f,1) and live(C.State(rows)):
            stock.append(f)
        f += 1
    expected = {SMALL:(182,365), LARGE:(84,170)}[q]
    assert legal == stock == list(range(2,expected[0]+1,2)) and f == expected[1]
    return legal, f


def seed(q, f):
    return f'V22SEED1\nbound 2400\nexact {P} {E}\nexact {q} {f}\n'


def pair_seed(f,j):
    return seed(SMALL,f) + f'exact {LARGE} {j}\n'


def paired(small, large):
    """Raw live two-axis cells and those excluded by marginal disjunctions."""
    outcomes = []
    for f in domain(SMALL)[0]:
        for j in domain(LARGE)[0]:
            x = P**E * SMALL**f * LARGE**j
            t = sigma(P,E) * sigma(SMALL,f) * sigma(LARGE,j)
            rows = [(P,E),(SMALL,f),(LARGE,j)]
            legal = t <= 2*x and all(t%r**(h+1) for r,h in rows) and x*(t//gcd(x,t)) <= B
            assert legal == live(C.State(rows))
            if legal:
                outcomes.append((f,j))
    assert len(outcomes) == 1884
    return outcomes, [(f,j) for f,j in outcomes if f not in small and j not in large]


def main():
    assert __debug__, 'assertions are required'
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare',action='store_true',help='write exploratory V22 seeds under Work/')
    args = p.parse_args()
    domains = {q:domain(q) for q in (SMALL,LARGE)}
    if args.prepare:
        (HERE/'Work').mkdir(exist_ok=True)
        for q, (vals, _) in domains.items():
            for f in vals:
                (HERE/'Work'/f'Q{q}f{f}.seed').write_text(seed(q,f), encoding='ascii')
        return
    registry = load_registry(HERE/'Registry.json')
    proved = {}
    for q, (vals, tail) in domains.items():
        closed = []
        partial = []
        for path in sorted((HERE/'Certificates').glob(f'Q{q}f*.v22')):
            stem, *suffix = path.name.split('.')
            f = int(stem.split('f')[1])
            assert f in vals and suffix in (['v22'], ['partial','v22'])
            result = Verify.verify_summary(seed(q,f),path.read_text(encoding='ascii'),
                                           registry=registry,collect_open=False)
            assert result.proved == (suffix == ['v22']), path
            (closed if result.proved else partial).append(f)
            print(json.dumps({'pivot':q,'f':f,'proved':result.proved,'closed_leaves':result.closed_leaves,
                              'open_leaves':result.open_leaves,'operators':result.operators}),flush=True)
        proved[q] = set(closed)
        print(json.dumps({'key':[P,E],'factorization':[SMALL,LARGE],'pivot':q,'domain':vals,'tail':tail,
                          'proved':sorted(closed),'partial':sorted(partial),'open':sorted(set(vals)-set(closed))}),flush=True)
    union, left = paired(proved[SMALL],proved[LARGE])
    direct = set()
    pairs_registry = load_registry(HERE/'PairRegistry.json')
    def pair_prime(n):
        return pairs_registry(n) or registry(n)
    for path in sorted((HERE/'Certificates').glob('P*.v22')):
        f,j = map(int,path.stem[1:].split('_'))
        assert (f,j) in left and (f,j) not in direct
        result = Verify.verify_summary(pair_seed(f,j),path.read_text(encoding='ascii'),
                                        registry=pair_prime,collect_open=False)
        assert result.proved, path
        direct.add((f,j))
        print(json.dumps({'pair':[f,j],'proved':True,'closed_leaves':result.closed_leaves,
                          'operators':result.operators}),flush=True)
    assert proved[SMALL] == {122,132,134,142,144,152,154,158,160,164,168,170,174,176,178,180,182}
    assert proved[LARGE] == {50,54,56,60,64,66,70,74,76,78,80,82,84}
    assert len(left) == 1572 and len(direct) == 36
    remainder = set(left)-direct
    eliminated_small = sorted(set(domains[SMALL][0])-{f for f,_ in remainder})
    eliminated_large = sorted(set(domains[LARGE][0])-{j for _,j in remainder})
    print(json.dumps({'key':[P,E],'paired_live':len(union),'paired_excluded_by_verified_marginals':len(union)-len(left),
                      'direct_pairs':sorted(direct),'paired_open':len(remainder),
                      'eliminated_marginals_after_joint_union':{SMALL:eliminated_small,LARGE:eliminated_large}}),flush=True)


if __name__ == '__main__':
    main()
