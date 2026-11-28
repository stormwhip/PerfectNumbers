"""Discovery-only harvest of every sealed forest/tree descriptor in the repository.

Not an acceptance input.  Forest trees are row-independent: a tree of primes in
which every owner divides a sigma of its parent can be re-rooted at any desired
compulsory prime.  Only the DP evaluation (which depends on the exact row) is
replayed by the sealed verifier.
"""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'forest_harvest.json'


def as_edges(owners):
    """Normalise an owner collection to a list of (prime, parent)."""
    out = []
    if isinstance(owners, dict):
        for q, z in owners.items():
            try:
                out.append((int(q), int(z)))
            except Exception:
                return []
    elif isinstance(owners, list):
        for item in owners:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                try:
                    out.append((int(item[0]), int(item[1])))
                except Exception:
                    return []
            elif isinstance(item, dict) and 'q' in item and 'parent' in item:
                out.append((int(item['q']), int(item['parent'])))
            else:
                return []
    return out


def walk(obj, found):
    if isinstance(obj, dict):
        if 'roots' in obj and 'owners' in obj:
            try:
                roots = [int(q) for q in obj['roots']]
                owners = as_edges(obj['owners'])
                head = int(obj.get('head', 1))
            except Exception:
                roots, owners, head = None, None, None
            if roots is not None and owners is not None and 1 <= head <= 1024:
                found.append({'roots': roots, 'owners': owners, 'head': head})
        for v in obj.values():
            walk(v, found)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, found)


def main():
    found = []
    for path in ROOT.joinpath('Research').rglob('*'):
        if not path.is_file():
            continue
        name = path.name
        try:
            if name.endswith('.json.gz'):
                data = json.loads(gzip.decompress(path.read_bytes()))
            elif name.endswith('.json'):
                data = json.loads(path.read_bytes())
            else:
                continue
        except Exception:
            continue
        walk(data, found)
    # de-duplicate
    seen = set()
    trees = []
    for t in found:
        key = (tuple(t['roots']), tuple(sorted(t['owners'])), t['head'])
        if key in seen:
            continue
        seen.add(key)
        trees.append(t)
    OUT.write_text(json.dumps(trees, separators=(',', ':')))
    n = len(trees)
    nodes = len({p for t in trees for p in [*t['roots'], *(q for q, _ in t['owners'])]})
    print('distinct preserved trees', n, 'distinct nodes', nodes)
    from collections import Counter
    roots = Counter(p for t in trees for p in t['roots'])
    print('top roots', roots.most_common(20))
    return trees


if __name__ == '__main__':
    main()
