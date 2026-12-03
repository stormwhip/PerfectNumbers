"""Cold verifier and forest-comparator replay, standard library only.

python -I -S -B Research/ExactPricing2400/Verify.py
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

H = Path(__file__).resolve().parent
R = H.parent
sys.path.insert(0,str(H))
from Pricing import B, Q, S, Dual, State, logn, need, sigma

# Only the frozen *comparator* and installed prime-certificate path use these.
# Reduced-cost verification does not call either frozen forest recurrence.
sys.path[1:1] = [str(R/'AstraFinalAfternoon2400'/'ElevenThirteen'),
                str(R/'Session20261126'), str(R/'FlashOvernight2400'/'Keys13')]
from PivotCheck import C, exact_leaf
from Verify13 import prime_fn

FIBERS = (4,126,130)


def load(f, targets=(), small=3, extras=(), *, baseline=True):
    d = json.loads((H/f'ForestF{f}.json').read_bytes())
    need(d['f'] == f, 'fiber mismatch')
    fixed = [(13,6),(5229043,f)]
    need(sigma(*fixed[0]) == fixed[1][0], 'pivot mismatch')
    prime = prime_fn(d['ecpp'],set())
    row = d['row']
    s = State(fixed,row,prime,extras,targets,small)
    if not baseline:
        return s, None
    fs = C.State(fixed)
    need(not fs.conflict and (s.X,s.D) == (fs.X,fs.D), 'historical state mismatch')
    C.validate_forest(fs,row['roots'],row['owners'],row['head'],prime)
    u = C.Forest(fs,row['roots'],dict(row['owners']),row['head']).lower()[0]
    v = exact_leaf(fixed,row['roots'],row['owners'],row['head'])
    need(u == v and 1 < u <= B, 'historical bounds mismatch or unexpectedly closed')
    return s, u


def decimal_interval(lo,hi,den_lo,den_hi,figures=6):
    unit = 10**figures
    lower = (lo*unit)//(den_hi if lo>=0 else den_lo)
    upp = -((-hi*unit)//(den_lo if hi>=0 else den_hi))
    def out(i):
        a,b = divmod(abs(i),unit)
        return ('-' if i < 0 else '') + f'{a}.{b:0{figures}d}'
    return f'[{out(lower)},{out(upp)}]'


def report(value,baseline):
    blo,bhi = logn(baseline)
    den = logn(10)
    log10_baseline = decimal_interval(blo,bhi,*den)
    gap = decimal_interval(value-Q*bhi,value-Q*blo,*(Q*z for z in den))
    log10_bound = decimal_interval(value,value,*(Q*z for z in den))
    return f'baseline_log10={log10_baseline} witness_log10={log10_bound} delta={gap}'


def verify(path):
    start = perf_counter()
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    digest = sha256(raw).hexdigest()
    # Differential attribution uses the exact published settings as well as
    # the exact replayed scores; labels alone do not constrain an ablation.
    need(digest == 'ea342753aa9b053ed513d53fc59d277ca7200b38a994e31cb8f2b52648321d01',
         'published benchmark settings differ')
    d = json.loads(raw)
    need(tuple(state['f'] for state in d['states']) == FIBERS, 'bench state list')
    for record in d['states']:
        f = record['f']
        s, comparator = load(f,record['targets'],record['small'],record.get('extras',[]))
        best = {4:'capacity-7-characters',126:'characters',130:'characters'}[f]
        need({'forest-only','parity','characters',best} <= record['cases'].keys(),'missing benchmark axis')
        scores = {}
        for label,price in record['cases'].items():
            t0 = perf_counter()
            dual = Dual(s,price['theta'],price['flow'],price['alpha'],price['beta'],
                        price.get('parity',False),price.get('implicit',False),
                        price.get('characters',False))
            if label=='split-multitarget-Hensel':
                oldfloor = dual.outside_legacy()
                newfloor = dual.exterior_price()
                need(oldfloor is not None and newfloor is not None and newfloor>oldfloor,
                     'Hensel exterior-Euler differential not recovered')
                outside_delta = decimal_interval(newfloor-oldfloor,newfloor-oldfloor,*(Q*z for z in logn(10)))
                print('  conditional Hensel exterior-Euler improvement log10='+outside_delta,flush=True)
            value = dual.lower()
            need(value is not None and value == price['value'], f'invalid witness: {record["f"]} {label}')
            scores[label] = value
            print(f'f={record["f"]} {label} bits={comparator.bit_length()} {report(value,comparator)} '
                  f'closed={value > Q*logn(B)[1]} runtime={perf_counter()-t0:.3f}s',flush=True)
        need(scores['forest-only'] <= Q*logn(comparator)[1] and
             Q*logn(comparator)[0]-scores['forest-only'] <= 10**4*Q,
             'zero price should recover the supplied strict comparator')
        need(scores[best]>Q*logn(comparator)[1], 'missing strict improvement')
        if f==4:
            need(scores[best]>scores['capacity-3-characters']>scores['characters'], 'capacity result not recovered')
        if f==130 and 'split-multitarget-Hensel' in scores:
            need(scores['split-multitarget-Hensel']>=scores['split-multitarget-coarse'], 'Hensel caused regression')
        s.options.cache_clear()
        s.tail_info.cache_clear()
    print(f'PASS {path.name} sha256={digest} '
          f'time={perf_counter()-start:.3f}s')


if __name__=='__main__':
    verify(H/'Prices.json')
