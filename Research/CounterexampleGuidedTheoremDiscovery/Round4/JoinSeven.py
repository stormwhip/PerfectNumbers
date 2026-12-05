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
    leaves = [n for n in nodes if 'floor' in n]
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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('packets', type=Path, nargs='+')
    p.add_argument('--with-key', action='store_true', help='cold replay the inherited whole-key domain too')
    args = p.parse_args()
    receipts = [invoke(HERE.parent / 'Round3' / 'SevenReplay.py', path.resolve()) for path in args.packets]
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
