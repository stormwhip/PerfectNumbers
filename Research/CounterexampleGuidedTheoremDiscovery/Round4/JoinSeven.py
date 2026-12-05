"""Compose complementary cold-verified forest packets on matching exact pivots."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Round3'))
from VerifySevenUnion import invoke


def merge(nodes):
    """Merge verified nodes only. Return a normalized open/strict proof-domain tree."""
    if not nodes:
        return {'open': True}
    leaves = [n for n in nodes if 'floor' in n or n == {'strict_arithmetic': True}]
    if leaves:
        return {'strict': True}
    n = nodes[0]
    scope = n['pivot'], n['domain'], n['tail']
    if any((m['pivot'], m['domain'], m['tail']) != scope for m in nodes):
        raise ValueError('incompatible exact pivots; a common refinement is required')
    pivot, domain, tail = scope
    return {'pivot': pivot, 'tail': tail,
            'cases': {str(g): merge([m['cases'][str(g)] for m in nodes if str(g) in m['cases']])
                      for g in domain}}


def gaps(tree, path=()):
    if 'open' in tree:
        yield path
    for g, node in tree.get('cases', {}).items():
        yield from gaps(node, path + ((tree['pivot'], int(g)),))


def coverage(results):
    by_first = defaultdict(list)
    seen = set()
    for r in results:
        if r['key'] != [7, 24] or r['sha256'] in seen:
            raise ValueError('foreign key or repeated input packet')
        seen.add(r['sha256'])
        by_first[r['first']].append(r['proof'])
    output = {}
    for f, nodes in sorted(by_first.items()):
        tree = merge(nodes)
        missing = list(gaps(tree))
        output[f] = {'open_paths': missing, 'whole_first': not missing}
    return output


def low_receipts(report):
    """Adapt the dedicated arithmetic theorem's cold replay, never raw receipt JSON."""
    if report.keys() != {'2', '4'}:
        raise ValueError('wrong low-first theorem scope')
    for f, data in report.items():
        yield arithmetic_receipt(int(f), data['pivot'], data['old'], data['bare_tail'],
                                 data['closed'], data['open'], f'low-theorem:{f}')


def arithmetic_receipt(f, pivot, ds, tail, dead, live, rule):
    if (any(type(x) is not int or x <= 0 for vals in (ds, dead, live) for x in vals)
            or any(len(x) != len(set(x)) for x in (ds, dead, live))
            or set(dead) & set(live) or set(dead) | set(live) != set(ds)):
        raise ValueError('wrong arithmetic theorem partition')
    return {'key': [7, 24], 'first': f, 'sha256': rule,
            'proof': {'pivot': pivot, 'domain': ds, 'tail': tail,
                      'cases': {str(g): {'strict_arithmetic': True} for g in dead}}}


def frozen_round4_packets():
    """Exact release roster; never include a newly discovered scratch packet by glob."""
    r3 = HERE.parent / 'Round3'
    return [*(r3 / f'SevenF{f}.json' for f in (6,8,10,12,14,22,24,26,40,42,52,58,60)),
            *(HERE / f'CompulsoryF{f}.json' for f in (18,30,36,46)),
            *(HERE / (name + '.json') for name in ('MidSevenNestedPacket', 'NearSevenF52',
                'NearSevenF52G10', 'NearSevenF8G1', 'NearSevenF8G2'))]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('packets', type=Path, nargs='*')
    p.add_argument('--with-key', action='store_true', help='cold replay the inherited whole-key domain too')
    p.add_argument('--with-low', action='store_true', help='include the exact low-first arithmetic cuts')
    p.add_argument('--round4', action='store_true', help='prepend the frozen Round 4 proof roster and arithmetic cuts')
    p.add_argument('--high-returns', action='store_true', help='cold replay the Round 5 return-price transfers')
    args = p.parse_args()
    paths = (frozen_round4_packets() if args.round4 else []) + args.packets
    receipts = [invoke(HERE.parent / 'Round3' / 'SevenReplay.py', path.resolve()) for path in paths]
    if args.with_low or args.round4:
        receipts.extend(low_receipts(invoke(HERE / 'LowSeven.py', '--summary')))
    if args.high_returns:
        for name, f, open_field, opts in (('ReturnThirtySix', 36, 'arithmetic_open', ()),
                                           ('F46Return', 46, 'open', ()),
                                           ('ReturnThirtySix', 30, 'open', ('--thirty',))):
            data = invoke(HERE.parent / 'Round5' / (name + '.py'), *opts)
            if data['first'] != f:
                raise ValueError('wrong first for high return transfer')
            receipts.append(arithmetic_receipt(f, data['pivot'], data['domain'], data['tail'],
                                               data['closed'], data[open_field], f'{name}:{f}'))
    fibres = coverage(receipts)
    out = {'key': [7, 24], 'bound_exponent': 2400, 'forbidden': [19],
           'fibres': fibres, 'key_claimed': False, 'shards_claimed': 0}
    if args.with_key:
        inherited = invoke(HERE.parent / 'Round3' / 'VerifySevenUnion.py')
        new = {f for f, data in fibres.items() if data['whole_first']}
        if not fibres.keys() <= set(inherited['remaining']):
            raise ValueError('new input overlaps inherited coverage or is outside its domain')
        left = sorted(set(inherited['remaining']) - new)
        out['complete'] = sorted(set(inherited['complete']) | new)
        out['remaining'] = left
        out['key_claimed'] = not left
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
