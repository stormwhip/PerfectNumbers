"""Discovery: pack a forest checkpoint; acceptance is only through Replay.py."""
import gzip
import json
from pathlib import Path
import sys

H = Path(__file__).resolve().parent

for t in map(int, sys.argv[1:]):
    rec = json.loads((H.parent / 'Small' / 'Work' / f'{t}.grow.json').read_bytes())
    del rec['seen']
    raw = (json.dumps(rec,separators=(',',':'),sort_keys=True)+'\n').encode('ascii')
    (H / f'P19f{t}.forest.json.gz').write_bytes(gzip.compress(raw,mtime=0))
