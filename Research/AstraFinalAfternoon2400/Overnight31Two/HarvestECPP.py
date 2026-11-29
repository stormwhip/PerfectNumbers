"""Discovery-only harvest of every sealed ECPP chain in the repository, keyed by decimal integer.

Not an acceptance input: the sealed packet re-embeds the exact chain rows and
ForestVerify.py / Check31Forest.py replay them with the frozen prime kernel.
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'ecpp_harvest.json'


def _int(x):
    return isinstance(x, int)


def looks_like_rows(v):
    if not (isinstance(v, list) and v and isinstance(v[0], list) and len(v[0]) == 5):
        return False
    row = v[0]
    return (_int(row[0]) and row[0] > 2 and _int(row[1]) and _int(row[2]) and _int(row[3])
            and isinstance(row[4], (list, tuple)) and len(row[4]) == 2)


def main():
    db = {}
    files = 0
    for path in ROOT.joinpath('Research').rglob('*'):
        if not path.is_file():
            continue
        name = path.name
        try:
            if name.endswith('.json.gz'):
                raw = gzip.decompress(path.read_bytes())
            elif name.endswith('.json'):
                raw = path.read_bytes()
            else:
                continue
            data = json.loads(raw)
        except Exception:
            continue
        files += 1
        found = {}
        if isinstance(data, dict):
            if isinstance(data.get('ecpp'), dict):
                for k, v in data['ecpp'].items():
                    if str(k).isdigit() and looks_like_rows(v):
                        found.setdefault(int(k), v)
            if isinstance(data.get('extra'), dict):
                for k, v in data['extra'].items():
                    if str(k).isdigit() and looks_like_rows(v):
                        found.setdefault(int(k), v)
            for k, v in data.items():
                if isinstance(k, str) and k.isdigit() and looks_like_rows(v):
                    found.setdefault(int(k), v)
        elif isinstance(data, list) and looks_like_rows(data):
            found.setdefault(data[0][0], data)
        for q, rows in found.items():
            if q not in db or len(rows) > len(db[q]):
                db[q] = rows
    OUT.write_text(json.dumps({str(k): v for k, v in db.items()}, separators=(',', ':')))
    sizes = {}
    for q in db:
        sizes[len(str(q))] = sizes.get(len(str(q)), 0) + 1
    print('files scanned', files, 'distinct certified subjects', len(db))
    print('digit histogram', dict(sorted(sizes.items())))


if __name__ == '__main__':
    main()
