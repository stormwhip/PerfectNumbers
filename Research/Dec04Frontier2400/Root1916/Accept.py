"""Promote only independently proved V22 outputs. PARI is discovery only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

from Replay import HERE, R, seed, pair_seed, domain, Verify
from BigPrime import certify_ecpp, _decimal_json_subjects, load_registry


def gen(n):
    w = HERE/'Work'
    digest = sha256(str(n).encode('ascii')).hexdigest()
    cache = w/f'{digest}.ecpp'
    if cache.exists():
        rows = json.loads(cache.read_bytes())
    else:
        stage = w/f'Prime-{digest}.gp'
        stage.write_text(f'print(primecert({n}))\nquit\n', encoding='ascii')
        repo = R.parent
        gp = HERE.parent/'LowKeys/Work/pari/usr/bin/gp'
        r = subprocess.run(['wsl','-d','Ubuntu','--', gp.relative_to(repo).as_posix(), '-s','256M','-fq',
                            stage.relative_to(repo).as_posix()], cwd=repo, capture_output=True, timeout=90,check=True)
        rows = json.loads(r.stdout)
        assert certify_ecpp(n, rows)
        cache.write_text(json.dumps(rows)+'\n',encoding='ascii')
    return rows  # tentative registry replay authenticates cached rows


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--partial', action='store_true')
    a.add_argument('--max-new-prime-digits', type=int, default=350)
    a.add_argument('--registry',type=Path,default=HERE/'Registry.json')
    a.add_argument('trees',type=Path,nargs='*')
    args = a.parse_args()
    rp = args.registry
    registry = json.loads(rp.read_bytes()) if rp.exists() else {'schema':'V22ECPP1','ecpp':{}}
    w = HERE/'Work'
    jobs = args.trees
    if not jobs:
        jobs = [p.with_suffix('.v22') for p in sorted(w.glob('Q*.log'))
                if 'status=CLOSED_UNVERIFIED' in p.read_text(encoding='ascii')]
    for path in jobs:
        stem = path.name.split('.')[0]
        if stem.startswith('P'):
            f,j = map(int,stem[1:].split('_'))
            query = pair_seed(f,j)
        else:
            q,f = map(int,stem[1:].split('f'))
            assert f in domain(q)[0]
            query = seed(q,f)
        cert = path.read_text(encoding='ascii')
        ns = sorted({int(m) for m in re.findall(r'\b[0-9]{20,}\b',cert) if int(m)>=2**64})
        pending = [n for n in ns if str(n) not in registry['ecpp']]
        if any(len(str(n)) > args.max_new_prime_digits for n in pending):
            print(path.name,'SKIP: new ECPP subject above cap',max(map(lambda n:len(str(n)),pending)),flush=True)
            continue
        try:
            new = {str(n):gen(n) for n in pending}
            t = {'schema':'V22ECPP1','ecpp':registry['ecpp'] | _decimal_json_subjects(new)}
            tentative = w/(rp.stem+'.tentative.json')
            tentative.write_text(json.dumps(t,indent=2)+'\n',encoding='ascii')
            result = Verify.verify_summary(query,cert,registry=load_registry(tentative),collect_open=False)
            assert result.proved != args.partial
        except (OSError, ValueError, AssertionError, subprocess.SubprocessError) as exc:
            print(path.name,'FAILED:',repr(exc),flush=True)
            continue
        registry=t
        if new:
            rp.write_bytes(tentative.read_bytes())
        end = '.partial.v22' if args.partial else '.v22'
        dst = HERE/'Certificates'/(stem+end)
        if not dst.exists() or len(cert)<dst.stat().st_size:
            dst.write_text(cert,encoding='ascii',newline='\n')
        print(path.name,'PROVED' if result.proved else 'PARTIAL',result.closed_leaves,result.open_leaves,result.operators,flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
