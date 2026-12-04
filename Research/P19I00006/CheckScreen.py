"""Cold-replay the optional short V22 screen, never treating omissions as exclusions."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parent
sys.path.insert(0, str(R/'ProofTreeV22'))
from BigPrime import load_registry
from Verify import verify_summary

OPEN = (1,2,4,5,6,8,9,10,12,13,16,17,18,20,22,24,25,26,28,30,33,36,37,38,40,42)
Q = 109912203092239643840221


def main():
    assert __debug__
    work = HERE.parents[1]/'.v22-local/p19-screen'
    reg = load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')
    result = {}
    for f in OPEN:
        seed = f'V22SEED1\nbound 2400\nexact 19 18\nexact {Q} {f}\n'
        cert = work/f'{f}.v22'
        if not cert.exists():
            result[f] = dict(status='OPEN', reason='missing tree')
            continue
        s = verify_summary(seed, cert.read_text(encoding='ascii'), registry=reg, collect_open=False)
        result[f] = dict(status='PROVED' if s.proved else 'OPEN', closed_leaves=s.closed_leaves,
                         open_leaves=s.open_leaves, operators=s.operators)
    print(json.dumps(result, indent=2))


if __name__=='__main__':
    main()
