"""Inspect an existing (7,34) packet: sizes, root/owner counts, ECPP subject count."""
from hashlib import sha256
import gzip
import json
import sys
from pathlib import Path

H = Path(r'E:\PerfectNumbers\Research\AstraFinalAfternoon2400\Propagation')


def look(tag):
    p = H / f'Reserved438x12-{tag}.json.gz'
    raw = p.read_bytes()
    d = json.loads(gzip.decompress(raw))
    print(tag, 'sha', sha256(raw).hexdigest()[:16], 'records', len(d['records']),
          'ecpp', len(d['ecpp']))
    for r in d['records'][:3]:
        t = r['tree']
        V = set(t['roots']) | {q for q, z in t['owners']}
        print('  P', r['P'], 'bad', r['bad'], 'roots', len(t['roots']),
              'owners', len(t['owners']), 'head', t['head'], 'V', len(V))
        print('   roots', t['roots'][:8], '...' if len(t['roots']) > 8 else '')
        big = [q for q in V if q >= 2 ** 64]
        print('   V>=2^64', len(big), 'example bits', [q.bit_length() for q in big[:8]])


if __name__ == '__main__':
    for tag in sys.argv[1:]:
        look(tag)
