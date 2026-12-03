"""Reserve-conditioned exact near-Euler pairs. Standard-library replay."""
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter
from functools import cache

H = Path(__file__).resolve().parent
R = H.parents[1]
sys.path.insert(0,str(R/'Dec04Frontier2400'))
import NearOriginAbundance as baseline

n = baseline.n


def need(p,msg):
    if not p:
        raise ValueError(msg)


ABUNDANCE_DIGEST = '6f09e7a667274c6a49a5124e11f7aabcca5fa90f3ada36f7ac210b2a385e9489'


@cache
def residual():
    scope = n.scope()
    earlier = baseline.previous(scope)
    data = (baseline.HERE/'NearOriginAbundance.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(data).hexdigest()==ABUNDANCE_DIGEST,'abundance predecessor digest')
    old = json.loads(data,object_pairs_hook=n.unique_object)
    newest = set(map(int,old))
    need(len(old)==len(newest)==97 and all(k==str(int(k)) for k in old) and
         newest.isdisjoint(earlier) and newest<=scope.keys(),'abundance predecessor coverage')
    open_ = {q:c for q,c in scope.items() if q not in earlier and q not in newest}
    need(len(open_)==960 and Counter(open_.values())=={(0,0):820,(0,1):3,(1,0):130,(2,0):6,(3,0):1},
         'residual scope mismatch')
    return open_


def old_cost(q,tree):
    return baseline.parent.replay_row(q,tree)


def strict(q,coords,tree):
    return n.passes(q,coords,old_cost(q,tree))


def evaluate(path=H/'Forest.json.gz',compare=None):
    need(__debug__,'inherited assertions are required')
    start = perf_counter()
    open_ = residual()
    data = json.loads(gzip.decompress(path.read_bytes()),object_pairs_hook=n.unique_object)
    need(set(data)=={'direct','split'}, 'receipt layout')
    hits = {'direct':Counter(),'split':Counter()}
    seen = set()
    for kind,records in data.items():
        need(type(records)==dict and records,'empty receipt')
        for k,row in records.items():
            q = int(k)
            need(k==str(q) and q in open_ and q not in seen, f'non-new or repeated base {q}')
            need(type(row)==list, 'forest required')
            minimum = [[v[0],0,{}] for v in row]
            need(kind=='split' or row==minimum,'direct witness contains split')
            need(kind=='direct' or not strict(q,open_[q],minimum),'split not needed at advertised roots')
            weight = old_cost(q,row)
            need(n.passes(q,open_[q],weight), f'non-strict reserve price {q}')
            if compare is not None:
                need(compare(q,row)==weight, f'independent price disagreement at {q}')
            seen.add(q)
            hits[kind][open_[q]] += 1
    need(seen==open_.keys() and len(data['direct'])==944 and len(data['split'])==16,
         'missing residual pair or incorrect direct/split counts')
    print(json.dumps({'new':len(seen),'remaining':len(open_)-len(seen),
                      **{tag:{f'{i},{j}':count for (i,j),count in sorted(c.items())} for tag,c in hits.items()}},sort_keys=True))
    print(f'PASS {path.name} sha256={sha256(path.read_bytes()).hexdigest()} elapsed={perf_counter()-start:.3f}s',flush=True)


if __name__=='__main__':
    evaluate()
