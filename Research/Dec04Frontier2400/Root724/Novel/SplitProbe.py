"""Discovery-only complete-domain split probe; it makes no coverage claim."""
import argparse
from functools import cache
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from Replay import C, Q, B  # noqa: E402
from Recheck import child_domain  # noqa: E402


def make_forest(st, candidates, hints, maximum):
    roots = sorted(q for q in candidates if q not in st.rows and q not in st.bad and st.D % q == 0)
    seen = set(roots)
    queue = roots[:]
    edges = []
    i = 0
    while i < len(queue) and len(seen) < maximum:
        z = queue[i]
        i += 1
        for p in sorted(hints.get(z, ())):
            if p not in seen and p not in st.rows and p not in st.bad and st.D % p:
                seen.add(p)
                queue.append(p)
                edges.append((p,z))
    return roots, edges


def main():
    sys.set_int_max_str_digits(0)
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('f', type=int)
    arg.add_argument('pivot', help='literal prime or largest known with `max`')
    arg.add_argument('--limit', type=int, default=30000)
    arg.add_argument('--rounds', type=int, default=6)
    arg.add_argument('--edges', type=int, default=4000)
    arg.add_argument('--bits', type=int, default=2700)
    arg.add_argument('--values', type=int, nargs='*')
    arg.add_argument('--extra-root', type=int, action='append', default=[])
    arg.add_argument('--resume', action='store_true')
    opts = arg.parse_args()
    sys.path.insert(0, str(HERE.parent.parent / 'LowKeys'))
    from Donors import compute_factors, donors
    f = opts.f
    p = HERE.parent / 'Work'
    seed = p / f'grow{f}.json'
    if not seed.is_file():
        seed = p / f'discover{f}.json'
    seed = json.loads(seed.read_bytes())
    rows = [(7,24),(Q,f)]
    z = max(seed['roots']) if opts.pivot == 'max' else int(opts.pivot)
    ds, tail = child_domain(rows, (19,), z)
    print(f, z, 'direct domain', list(ds), 'bare tail', tail, flush=True)
    primes, edges, book = donors()
    # Owner edges are hints only and are not copied into an acceptance certificate.
    for q,p in seed['owners']:
        edges.setdefault(p,set()).add(q)
    primes |= set(book) | set(seed['roots']) | set(opts.extra_root)

    @cache
    def factors(q,g):
        return set(compute_factors(q,g,opts.limit))

    target = HERE/'Work'/f'p{f}-{str(z)[:12]}.json'
    report = {row['g']:row for row in json.loads(target.read_bytes())['records']} if target.is_file() else {}
    for g, rr in ds.items():
        if opts.values and int(g) not in opts.values:
            continue
        st = C.State(rr)
        prior = report.get(int(g)) if opts.resume else None
        if prior is not None and prior['strict_hint']:
            continue
        if prior is None:
            roots, ed = make_forest(st, primes | factors(z,int(g)), edges, opts.edges)
        else:
            roots, ed = prior['roots'].copy(), prior['owners'].copy()
        seen = set(roots) | {q for q,_ in ed}
        seen_inputs = set()
        obj = {}
        for i in range(opts.rounds + 1):
            if i < opts.rounds:
                forest = C.Forest(st, roots, ed, 20, record=True)
            else:
                forest = C.Forest(st, roots, ed, 20)
            value, used = forest.lower()
            obj = {'g':int(g), 'round':i, 'floor':len(str(value))-1, 'strict_hint':value>B,
                   'roots':roots,'owners':ed,'head':20}
            print(f, g, i, obj['floor'], len(roots), len(ed), flush=True)
            if value>B or i==opts.rounds:
                break
            old = len(seen)
            for q,e,c in sorted(forest.witness(used), key=lambda t:-t[2]):
                if (q,e) in seen_inputs or c<2 or q.bit_length()*e>opts.bits:
                    continue
                seen_inputs.add((q,e))
                for s in sorted(factors(q,e) - seen - set(st.rows) - set(st.bad)):
                    seen.add(s)
                    if st.D%s==0:
                        roots.append(s)
                    else:
                        ed.append((s,q))
            if old==len(seen):
                break
        g = int(g)
        if g not in report or obj['strict_hint'] or (not report[g]['strict_hint'] and obj['floor'] >= report[g]['floor']):
            report[g] = obj
        target.write_text(json.dumps({'f':f,'pivot':z,'domain':list(map(int,ds)), 'tail':tail,
                                     'records':[report[key] for key in sorted(report)]}),encoding='ascii')


if __name__ == '__main__':
    main()
