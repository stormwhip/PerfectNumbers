import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
closed = json.loads((HERE / 'certs/closed.json').read_text())
resid = json.loads((HERE / 'Residual.json').read_text())['cells']
cover = json.loads((HERE / 'Coverage.json').read_text())
Bbits = 7973
print('closed table')
for r in closed:
    print('| %s | %d | %d | %d | %d | %d | %d |' % (
        r['key'], r['f'], r['h'], r['D_bits'], r['n_nodes'],
        len(r['roots']), r['forest_bits']))
print()
byf = {}
for r in cover['fibers']:
    byf[r] = {'H': cover['fibers'][r]['H'], 'D_bits': cover['fibers'][r]['D_bits'],
              'tail': cover['fibers'][r]['tail_first_h'], 'pivot': cover['fibers'][r]['pivot']}
cl = set(r['key'] for r in closed)
for f in ('1', '2', '12', '18'):
    H = byf[f]['H']
    op = [h for h in H if '%s_%d' % (f, h) not in cl]
    print('f=%s H=%d open=%d D=%d tail=%d pivot=%s' % (
        f, len(H), len(op), byf[f]['D_bits'], byf[f]['tail'], byf[f]['pivot']))
    print('   open H:', op)
print()
tops = sorted(resid, key=lambda r: r['total_bits'], reverse=True)[:12]
print('nearest residual gaps:')
for r in tops:
    print('  %s bits=%d gap=%d fixed=%s Umod4=%d Ubits=%d' % (
        r['key'], r['total_bits'], Bbits - r['total_bits'], r['fixed_euler'],
        r['U_mod4'], r['U_bits']))
