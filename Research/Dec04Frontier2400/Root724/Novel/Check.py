"""Cold-replay complete or partial exact split certificates under (7,24)."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from Replay import B, C, HISTORY, Q, PrimeRegistry, domain, exact_absence_bound, new_forest, require  # noqa: E402
from Recheck import child_domain  # noqa: E402


def load(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, f'duplicate JSON key: {k}')
            result[k] = v
        return result
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    return json.loads(raw, object_pairs_hook=unique), sha256(raw).hexdigest()


def check(path, eligible):
    obj, digest = load(path)
    require(set(obj) == {'first','pivot','cases','ecpp'}, 'unexpected packet fields')
    f, q, cases = obj['first'], obj['pivot'], obj['cases']
    require(type(f) is int and f in eligible and type(q) is int and q > 2, 'proof outside novel first domain')
    rows = [(7,24),(Q,f)]
    state = C.State(rows)
    prime = PrimeRegistry(obj['ecpp'])
    used = set()

    def prove(p):
        if p >= 2**64:
            used.add(p)
        return prime(p)

    require(prove(q) and q not in {7,Q,19} and state.D % q == 0,
            'second pivot not a proved prime divisor of compulsory D')
    choices, tail = child_domain(rows,(19,),q)
    require(type(cases) is dict and cases and cases.keys() <= choices.keys(), 'unexpected exact split cases')
    results = []
    for g in sorted(cases, key=int):
        leaf = cases[g]
        require(set(leaf) == {'roots','owners','head'}, 'unexpected leaf fields')
        roots, edges, head = (leaf[k] for k in ('roots','owners','head'))
        require(type(roots) is list and all(type(p) is int and p > 2 for p in roots)
                and type(edges) is list and all(type(e) is list and len(e) == 2 and
                    all(type(p) is int and p > 2 for p in e) for e in edges), 'invalid labels')
        child = choices[g]
        st = C.State(child)
        require(st.bad == (19,) and not st.conflict, 'invalid exact child')
        C.validate_forest(st, roots, edges, head, prove)
        a = C.Forest(st, roots, edges, head).lower()[0]
        b = exact_absence_bound(child, roots, edges, head, (19,), B)
        require(a == b and a > B, 'forest did not give the same strict bound in both recurrences')
        results.append({'g':int(g), 'floor':len(str(a))-1, 'roots':len(roots), 'edges':len(edges)})
    require(used == prime.subjects, 'unused certificate subject')
    return {'sha256':digest,'first':f,'pivot':q,'domain':list(map(int,choices)), 'tail':tail,
            'leaves':results,'open':sorted(map(int,choices.keys()-cases.keys())),
            'complete':cases.keys()==choices.keys()}


def run():
    if not __debug__:
        raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare', action='store_true', help='require the default bundle receipt exactly')
    parser.add_argument('packets', type=Path, nargs='*')
    args = parser.parse_args()
    direct, _ = domain()
    parent_list = [new_forest(direct,p)['f'] for p in HERE.parent.glob('Forest*.json')]
    parent_new = set(parent_list)
    require(len(parent_list) == len(parent_new), 'duplicate parent first fiber')
    eligible = set(direct) - HISTORY - parent_new
    records = [check(p,eligible) for p in (args.packets or sorted(HERE.glob('Split*.json')))]
    require(len({r['first'] for r in records}) == len(records), 'duplicate first fiber')
    new = {r['first'] for r in records if r['complete']}
    receipt={'existing_complete':sorted(HISTORY|parent_new),
                      'new_complete':sorted(new),'remaining':sorted(eligible-new), 'records':records,
                      'key_closed':not (eligible-new),'shards_claimed':0}
    if args.compare:
        require(not args.packets, 'pinned comparison requires the default complete packet bundle')
        require(receipt == load(HERE/'FinalReceipt.json')[0], 'pinned split receipt differs')
    print(json.dumps(receipt,indent=2))


if __name__ == '__main__':
    run()
