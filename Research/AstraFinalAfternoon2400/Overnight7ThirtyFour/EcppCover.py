"""Check ECPP chain coverage of the union ECPP pool for a saved forest."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(path):
    cert = json.loads(Path(path).read_text())
    big = set()
    for q, z in cert['owners']:
        big.add(int(q))
        big.add(int(z))
    big |= set(cert['roots'])
    big = {p for p in big if p >= 2 ** 64}
    u2 = json.loads((HERE / 'union_edges2.json').read_text())
    keys = set(int(k) for k in u2['ecpp_keys'])
    miss = big - keys
    print('forest', path, 'nodes', len(big), 'has ecpp', len(big) - len(miss),
          'missing', len(miss), flush=True)
    if miss:
        print('missing bit lengths', sorted(p.bit_length() for p in miss)[:40],
              flush=True)
        (HERE / 'Work' / 'missing_ecpp.json').write_text(
            json.dumps(sorted(miss)))


if __name__ == '__main__':
    main(sys.argv[1])
