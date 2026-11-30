"""Lead-side independent ranking probe: current 43 open keys x historical unchecked-remainder bits.
Read-only; prints a compact table. Source: Research/Session20261126/OpenFrontier.tsv (historical 110 keys)
filtered by the exact key set of Research/DualKeyBreakthrough2400/OpenFrontier.json."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
fr = json.loads((ROOT / 'Research/DualKeyBreakthrough2400/OpenFrontier.json').read_bytes())
keys = {tuple(map(int, k.split(','))) for k in fr['KeyToShards']}
rows = list(csv.DictReader((ROOT / 'Research/Session20261126/OpenFrontier.tsv').read_text(encoding='utf-8-sig').splitlines(),
                           delimiter='\t'))
by = {(int(r['p']), int(r['e'])): r for r in rows}
missing = keys - set(by)
print('current keys', len(keys), 'in historical tsv', len(keys & set(by)), 'missing', sorted(missing))
tab = []
for k in sorted(keys & set(by)):
    r = by[k]
    tab.append((float(r['unchecked_remainder_bits']), k, int(r['e']) + 1, r['known_small_prime_divisors'], r['indices'],
                len(fr['KeyToShards'][f'{k[0]},{k[1]}'])))
tab.sort()
print(f"{'key':>10} {'e+1':>10} {'unchecked_bits':>14} {'#shards':>7}  known_small  indices")
for b, k, n, sp, ix, ns in tab:
    print(f'{str(k):>10} {n:>10} {b:>14.2f} {ns:>7}  {sp[:40]:<40} {ix[:20]}')
