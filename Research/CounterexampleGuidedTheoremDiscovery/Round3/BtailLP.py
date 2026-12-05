"""Cold Road B tail checker; optional discovery uses a separate historical checkout."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from BtailModel import domain, model, verify

# Trial-divisor checking in the model supplements these witnessed factors
# of the finite exception rows. No assertion about source primality is made.
FACTORS = {
    1595417: (1279, 4993),
    159738511301: (211, 223, 937, 3643),
    380970086531213107: (1009, 1399, 1669, 324298921),
    357981091476544710734887162505091797558189137304157993137637427: (163,119839,197947861),
    28394211941683219329206851944750280544377949345999948534438549041389136259210281: (43,19954093),
    186118267689687751226487531650514625995310698194076157028092791953985281100999443377840439042887294460469331775859813900356585392943147102531: (25981,),
}


def path(q):
    return HERE/f'Btail{q}.json'


def cold(q):
    stored = json.loads(path(q).read_bytes())
    assert stored['edge']==q
    full, legal = domain(q)
    verified = set()
    for a, proof in stored['proofs'].items():
        a = int(a)
        assert a in legal and a not in verified
        m = model(q,a,stored['policy'],proof)
        assert verify(m, proof['multipliers']) == proof['gap']
        verified.add(a)
    print(f'B/{q}: even 2..{full[-1]}, {len(full)} total, {len(full)-len(legal)} direct; '
          f'new exact witnesses {sorted(verified)}', flush=True)
    return verified


def discovery(args):
    ref = args.reference
    cross = ref / 'Research' / 'OpenSourceSolverResearch' / 'CrossKeyAOE'
    sys.path.insert(0, str(cross/'RoadB-LP'))
    import Check as base
    from Batch import make_proof
    from Discover import solve
    from BtailModel import sigma
    past = base.load(args.q)
    past_diag = json.loads(base.file(args.q).with_suffix('.diagnostics').read_bytes())
    policy = args.k, args.num, args.den
    dest = args.out or path(args.q)
    stored = (json.loads(dest.read_bytes()) if dest.exists() else
              {'edge':args.q, 'policy':policy, 'proofs':{}})
    assert tuple(stored['policy']) == policy and stored['edge'] == args.q
    for a in args.a or past['remaining']:
        if str(a) in stored['proofs']:
            continue
        p = make_proof(args.q,a,args.limit,past_diag.get(str(a)))
        for q, fs in FACTORS.items():
            p['extra'][f'{q}:2'] = [f for f in fs if sigma(q,2)%f == 0]
        print(f'edge={args.q}, a={a}, {p["factors"]=}', flush=True)
        m = model(args.q,a,policy,p)
        result = solve(m,diagnostic=True)
        if result and 'gap' in result:
            stored['proofs'][str(a)] = p | result
            print('EXACT GAP',result['gap'], flush=True)
            dest.write_text(json.dumps(stored,indent=2)+'\n', encoding='utf-8')
    print('REMAINING RELATIVE TO HISTORICAL CHECKPOINT:',
          sorted(set(past['remaining']) - set(map(int,stored['proofs']))), flush=True)


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    ap = argparse.ArgumentParser()
    ap.add_argument('q', type=int, choices=(41,43))
    ap.add_argument('--reference', type=Path, help='read-only local history; enables solver discovery')
    ap.add_argument('--k', type=int, default=256)
    ap.add_argument('--num', type=int, default=21)
    ap.add_argument('--den', type=int, default=20)
    ap.add_argument('--a', type=int, nargs='*')
    ap.add_argument('--limit', type=int, default=12000)
    ap.add_argument('--out', type=Path)
    args = ap.parse_args()
    if args.reference:
        discovery(args)
    else:
        cold(args.q)


if __name__ == '__main__':
    main()
