"""Analyze stalled leftovers from saved growth results (discovery side, sympy)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

def analyze(name):
    import sympy
    rec = json.loads(Path(name).read_bytes())
    print('==', rec['tag'], 'h', rec.get('h'), 'head', rec['head'], 'digits_last_hist', rec['hist'][-1] if rec.get('hist') else None)
    for z, f, C in rec.get('leftovers', []):
        bits = C.bit_length()
        prim = sympy.isprime(C) if bits < 4000 else None
        print(f'  z={z.bit_length()}b f={f} C={bits}b prime={prim} mod4={C % 4}')
    # also raw added list summary
    added = rec.get('added', [])
    print('  owners', len(added), 'certs', [(int(k).bit_length()) for k in rec.get('ecpp', {})])

if __name__ == '__main__':
    for name in sys.argv[1:]:
        analyze(name)
