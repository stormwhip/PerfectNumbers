"""Exact conditional axes below the three primary cuts of FactorAxes."""
from math import prod
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import FactorAxes as A
from H26 import registry, E

# primary exponent, second owner, second exponent, divisors of its output
CASES = {
    'six2': (6, A.H26_SIX_OWNER, 2, (3, 783488521, 32908831415323, 86613745537384085464074199, 113289626626786349449159610331552927001176836362217983)),
    'eight2': (8, A.H26_EIGHT_OWNER, 2, (3, 49207, 40479223, 2459209111, 139245874445792675067560770399988600673546689796700489)),
    'eight4': (8, A.H26_EIGHT_OWNER, 4, (113907212261, 225148031981, 4237101962304533193623641, 66844111814626292372311, 576454140218067492335701736534989656025347493842883298651414776599610301700794471)),
    'eighteen2': (18, A.H26_EIGHTEEN_FACTORS[-1], 2, (43, 7282632569897603709240187)),
    'eighteen4': (18, A.H26_EIGHTEEN_FACTORS[-1], 4, (861186535152910146208811, 113871876746750232091771382771)),
}


SQUARES = {
    'six2': (3,589159,7118608946809,22887488348598699139,58655155242494563,759848584890767964116642837204228586794452849763773),
    'eight2': (3,67,197713,14457917198615671090999141,72355678887511570911979,466396233398986577844902055628801964243383577125573),
    'eight4': (7,13,73,4447,1020117397297,105679620773730838686646867,104341420098411112083732822285932334139398398727579489148475289864420119487942025465735422030845443434719965558480447),
    'eighteen2': (3,1153,381356431,650438813225701,61814265462586123842133),
}


def setup(case):
    e, q, j, factors = CASES[case]
    _, hints = A.H26Banks.setup()
    p = A.H26Banks.P
    parents = {6: (127, 18974257, 185181981979, q),
               8: (7, 19, 646981, 4024507, 40043070799, 11149804207, A.H26_EIGHT_FACTOR, q),
               18: A.H26_EIGHTEEN_FACTORS}[e]
    reg = A.O.owner_registry()
    ec = registry((HERE/'H26DescPrimes.json',HERE/'H26LowerPrimes.json',HERE/'H26DeepPrimes.json'))
    def certified(x):
        return ec(x) or reg(x) or (str(x) in A.PRIME_BOOK and A.verify_prime(x, A.PRIME_BOOK, reg))
    A.O.owner_registry = lambda: certified
    assert all(certified(x) for x in (*parents, *factors))
    assert A.R.C.sigma(p,e) % prod(parents) == A.R.C.sigma(q,j) % prod(factors) == 0
    rows = {**A.H26Banks.seed(26), p:e, q:j}
    extra = SQUARES.get(case, ())
    assert not extra or (A.R.C.sigma(factors[-1],2)==prod(extra) and all(certified(x) for x in extra))
    assert A.R.C.sigma(q,j)==prod(factors)
    return rows, [12,26,p,e,q,j], (*hints,*parents,*factors,*extra), factors[-1]


DOMAINS = {'six2':[2,4,6,8], 'eight2':[1,2,4,5,6,8], 'eight4':[2,4],
           'eighteen2':list(range(2,15,2)), 'eighteen4':list(range(2,13,2))}


def check(case):
    rows,scope,hints,owner=setup(case)
    axis=A.exact_split(rows,owner,DOMAINS[case])
    leaves=[A.close_leaf({**rows,owner:e},scope+[owner,e],hints) for e in axis['spectrum']]
    assert all(x['closed'] for x in leaves)
    return dict(scope=scope,split=axis,leaves=leaves,closed=True)


if __name__ == '__main__':print(json.dumps(check(sys.argv[1])))
