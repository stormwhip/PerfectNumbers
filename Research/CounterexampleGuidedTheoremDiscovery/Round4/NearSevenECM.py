"""Discovery-only bounded ECM per unresolved branch (forced and witness residuals)."""
import argparse
from math import gcd
from pathlib import Path
from subprocess import run, TimeoutExpired
import sys
from time import perf_counter

from NearSevenSearch import R3, TARGET, B, C, Q, child_domain, read, store
from SevenEcm import ECM, LIB
from sympy import divisors, isprime


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('first', type=int, choices=TARGET)
    p.add_argument('second', type=int, nargs='+')
    p.add_argument('--scratch', type=Path, required=True)
    p.add_argument('--prior-stage')
    p.add_argument('--count', type=int, default=14)
    p.add_argument('--seconds', type=float, default=3)
    p.add_argument('--b1', type=int, default=12000)
    p.add_argument('--curves', type=int, default=48)
    p.add_argument('--mandatory', action='store_true')
    a = p.parse_args()
    a.scratch = a.scratch.resolve()
    if not set(a.second) <= TARGET[a.first] or R3 == a.scratch or R3 in a.scratch.parents or (a.prior_stage and not a.prior_stage.isalnum()):
        p.error('bad target, stage, or scratch')
    a.scratch.mkdir(parents=True, exist_ok=True)
    seen = {}; start = perf_counter()
    source = read(R3 / f'SevenTrialF{a.first}.json')['records'][str(a.first)]['split']
    ds, _ = child_domain([(7, 24), (Q, a.first)], (19,), source['pivot'])
    for g in a.second:
        prefix = f'NearSevenF{a.first}G{g}'; rows = ds[str(g)]
        state = C.State(rows)
        rec = source['cases'][str(g)] if not a.prior_stage else read(a.scratch / f'{prefix}{a.prior_stage}.json')['record']
        f = rec['forest']; ff = C.Forest(state, f['roots'], f['owners'], f['head'], record=True)
        v, mark = ff.lower()
        work = [(z, e, state.D) for z, e in rows] if a.mandatory else sorted(ff.witness(mark), key=lambda x: (-x[2].bit_length(), x[0]))
        work = list(dict.fromkeys(work)); found = {}; attempted = 0; records = []
        for z, e, c in work:
            if c <= 1:
                continue
            parts = {1: z-1}
            for d in divisors(e+1)[1:]:
                n = z**d-1
                for h, m in parts.items():
                    if d % h == 0:
                        n //= m
                parts[d] = n
                r = gcd(n, c)
                if a.mandatory:
                    for q in f['roots']:
                        while r % q == 0:
                            r //= q
                if r <= 1 or isprime(r):
                    continue
                if r not in seen:
                    try:
                        process = run(['wsl','-d','Ubuntu','--','timeout',str(a.seconds),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c',str(a.curves),str(a.b1)],input=f'{r}\n', text=True, capture_output=True, timeout=a.seconds+4)
                        values = {int(t) for t in process.stdout.split() if t.isdecimal()}
                    except TimeoutExpired:
                        values = set()
                    seen[r] = {q for q in values if 2 < q < r and r % q == 0 and isprime(q)}
                keep = sorted(q for q in seen[r] if C.sigma(z,e) % q == 0)
                if keep:
                    found.setdefault(f'{z},{e}',set()).update(keep)
                records.append({'owner':z,'exponent':e,'component':d,'bits':r.bit_length(),'prime_hints':keep})
                attempted += 1
                if attempted >= a.count:
                    break
            if attempted >= a.count:
                break
        stage = 'ECMMandatory' if a.mandatory else 'ECMWitness'
        store(a.scratch / f'{prefix}{stage}Factors.json', {k: sorted(qs) for k, qs in found.items()})
        store(a.scratch / f'{prefix}{stage}.json', {'first':a.first,'second':g,'start_floor':len(str(v))-1,'prior_stage':a.prior_stage,'B1':a.b1,'curves':a.curves,'seconds_cap':a.seconds,'records':records})
        print(a.first,g,stage,len(records),sum(map(len,found.values())),round(perf_counter()-start,3),flush=True)


if __name__ == '__main__':
    main()
