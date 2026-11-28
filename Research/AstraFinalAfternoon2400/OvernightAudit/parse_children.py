"""Parse the per-batch children audit logs into one JSON (the batches are small subprocess runs;
each printed its result line, which is the evidence)."""
import json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = {}
pat = re.compile(r'^(A6|A10):(\d+) excluded V>B, E entries (\d+) in ([\d.]+) s')
for log in sorted(HERE.glob('ch[0-9]*.log')):
    raw = log.read_bytes()
    for enc in ('utf-8', 'utf-16'):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    for line in text.splitlines():
        m = pat.match(line.strip())
        if m:
            out['%s,%s' % (m.group(1), m.group(2))] = {
                'VgtB': True, 'E': int(m.group(3)), 'secs': float(m.group(4)), 'log': log.name}
expected = ['A6:%d' % f for f in range(30, 39, 2)] + ['A10:%d' % f for f in range(22, 37, 2)]
missing = [t for t in expected if t.replace(':', ',') not in out]
assert not missing, missing
json.dump(out, open(HERE / 'children_audit.json', 'w'), indent=0)
print('children_audit.json:', len(out), 'tokens; A6', sum(1 for k in out if k.startswith('A6')),
      'A10', sum(1 for k in out if k.startswith('A10')))
