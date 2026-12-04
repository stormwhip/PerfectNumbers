"""Optional untrusted search cache from the preceding paired run (never a replay prerequisite)."""
import json
import re
from pathlib import Path
import sys
from Scope import HERE, cases

hist = Path(sys.argv[1]); work = HERE / 'Work'
registry = {}
for p in hist.glob('P[0-9a-f]?????????????.json'):
    try:
        registry.update(json.loads(p.read_bytes())['ecpp'])
    except (ValueError, KeyError):
        continue
all_small = set()
if len(sys.argv) > 2:
    all_small.update(map(int, Path(sys.argv[2]).read_text().split()))
# Extract likely divisors from previous stock split witnesses, including the
# immediate child seeds. No status of any prior output is accepted here.
pattern = re.compile(rb'(?m)^(?:split |exact )(\d+)')
for name, s, _ in cases():
    priors = sorted(hist.glob(name + '*'))
    priors = [p for p in priors if p.suffix in {'.v22', '.seed'} and
              (len(p.stem) == len(name) or not p.stem[len(name)].isdigit())]
    found = set()
    for p in priors:
        t = p.read_bytes()
        found.update(map(int, pattern.findall(t)))
        if p.stem == name or p.stem == name + 'EndExtreme':
            print('prior', p.stem, len(t), t.splitlines().count(b'open'))
    a = work / f'{name}.allow'
    seed_large = {int(p) for p in pattern.findall(s.encode()) if int(p) >= 2**64}
    large = seed_large | {p for p in found if p >= 2**64 and str(p) in registry}
    small = {p for p in found | all_small if 75000 < p < 2**64}
    for path, values in ((a, large), (work / f'{name}.hints', small)):
        path.write_text(''.join(f'{n}\n' for n in sorted(values)), encoding='ascii', newline='\n')
    print('hints', name, len(small), len(large), len(priors))
(work / 'HistoricalRegistry.json').write_text(json.dumps(registry, separators=(',', ':')), encoding='ascii')
