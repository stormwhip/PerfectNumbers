"""Discovery only: generate and independently check a registry for chosen root factors."""
import argparse
from hashlib import sha256
import gzip
import json
from pathlib import Path
import subprocess
import sys

H = Path(__file__).resolve().parent
R = H.parent
sys.path.insert(0, str(R / 'ProofTreeV22'))
from BigPrime import _decimal_json_subjects, certify_ecpp


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('t', nargs='+', type=int)
    ap.add_argument('--gp', default='Research/P19I00006/Small/Work/pari/usr/bin/gp')
    args = ap.parse_args()
    work = H.parents[1] / '.v22-local' / 'p19-screen'
    chains = json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']
    for t in args.t:
        for pent in json.loads((work/f'{t}.factors.json').read_bytes())['roots']:
            p = int(pent)
            if p < 2**64 or pent in chains:
                continue
            digest = sha256(pent.encode()).hexdigest()
            cached = R / 'NightOrder' / 'ECPP' / (digest[:24]+'.json.gz')
            if cached.is_file():
                cert = json.loads(gzip.decompress(cached.read_bytes()))
            else:
                gp_in = work / (digest+'.gp')
                gp_in.write_text(f'print(primecert({p}))\nquit\n', encoding='ascii')
                cmd = ['wsl', '-d', 'Ubuntu', '--', args.gp, '-s', '512M', '-fq', gp_in.relative_to(H.parents[1]).as_posix()]
                cert = json.loads(subprocess.run(cmd, capture_output=True, timeout=250, check=True).stdout)
            assert certify_ecpp(p, cert)
            chains.update(_decimal_json_subjects({pent: cert}))
            (work/'root-registry.json').write_text(json.dumps({'schema':'V22ECPP1', 'ecpp':chains})+'\n', encoding='ascii')
            print(t, len(pent), 'certified', len(cert), flush=True)


if __name__ == '__main__':
    main()
