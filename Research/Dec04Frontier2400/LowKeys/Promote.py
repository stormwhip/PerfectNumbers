"""Discover required ECPP subjects and promote only independently replayed V22 trees.

Optional PARI executable is staged in Work/pari/usr/bin/gp (WSL); it is not
part of replay and never trusted without checking every ECPP level.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'ProofTreeV22')]
from BigPrime import certify_ecpp, _decimal_json_subjects, load_registry
import Verify
from Replay import seed, Q19, Q7


NUM = re.compile(r'\b[0-9]{20,}\b')


def pari_prove(n):
    w = HERE / 'Work'
    stage = w / 'NewPrime.gp'
    stage.write_text(f'print(primecert({n}))\nquit\n', encoding='ascii')
    prefix = HERE.relative_to(HERE.parents[2]).as_posix()
    cmd = ['wsl', '-d', 'Ubuntu', '--', prefix + '/Work/pari/usr/bin/gp', '-s', '256M', '-fq', prefix + '/Work/NewPrime.gp']
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=90, check=True)
    rows = json.loads(r.stdout)
    assert certify_ecpp(n, rows)
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('p', type=int, choices=(7,19))
    cli.add_argument('f', type=int, nargs='+')
    cli.add_argument('--partial', action='store_true')
    args = cli.parse_args()
    w = HERE / 'Work'
    path = HERE / 'Registry.json'
    registry_json = json.loads(path.read_bytes())
    q = Q19 if args.p == 19 else Q7
    for f in args.f:
        stem = f'P{args.p}f{f}'
        text = (w / (stem+'.v22')).read_text(encoding='ascii')
        ns = sorted({int(m) for m in NUM.findall(text) if int(m) >= 2**64})
        novel = {}
        for n in (n for n in ns if str(n) not in registry_json['ecpp']):
            digest = sha256(str(n).encode('ascii')).hexdigest()
            fcert = w / (str(n)+'.ecpp' if len(str(n)) < 100 else digest+'.ecpp')
            rows = json.loads(fcert.read_bytes()) if fcert.exists() else None
            if rows is None:
                rows = pari_prove(n)
                fcert.write_text(json.dumps(rows)+'\n', encoding='ascii')
            assert certify_ecpp(n, rows)
            novel[str(n)] = rows
            print('certified', n, flush=True)
        registry_json['ecpp'].update(_decimal_json_subjects(novel))
        tentative = w/'Registry.json'
        tentative.write_text(json.dumps(registry_json,indent=2)+'\n', encoding='ascii')
        result = Verify.verify_summary(seed(args.p,q,f), text, registry=load_registry(tentative), collect_open=False)
        if result.proved == args.partial:
            print(stem, 'not promoted: unexpected proved status', result.proved, flush=True)
            continue
        path.write_bytes(tentative.read_bytes())
        end = '.partial.v22' if args.partial else '.v22'
        (HERE/'Certificates'/(stem+end)).write_text(text, encoding='ascii', newline='\n')
        print(stem, result.proved, result.closed_leaves, result.open_leaves, result.operators, flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
