"""Certify discoveries from true cyclotomic blocks and distribute as search hints."""
import json
from math import prod
from pathlib import Path
import subprocess
import sys
import sympy
from Scope import HERE, BASE
from BigPrime import PrimeRegistry, prime64
W=HERE/'Work'
LOW='/mnt/e/PerfectNumbers/.agents/worktrees/research-dec04-2400/Research/Dec04Frontier2400/LowKeys/Work'
GP=f'{LOW}/pari/usr/bin/gp'
key=sys.argv[1]
B=int((W/f'{key}.input').read_text())
out=set()
for pp in W.glob(f'{key}.tail*.ecm'):
    ns=list(map(int,pp.read_text().split()))
    if not ns or prod(ns)!=B:continue
    out.update(p for p in ns if sympy.isprime(p))
if not out:
    print(key,'no new probable primes');raise SystemExit(0)
pool_path=W/'HistoricalRegistry.json';pool=json.loads(pool_path.read_bytes())
large={p for p in out if p>=2**64 and not BASE(p) and str(p) not in pool}
if large:
    cmd='default(parisizemax,1000000000);default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in sorted(large))
    data=subprocess.run(['wsl','-d','Ubuntu','--',GP,'-fq'],input=cmd.encode(),capture_output=True,check=True).stdout
    reg={str(c[0][0]):c for line in data.splitlines() if line.startswith(b'[[') and (c:=json.loads(line))}
    assert set(reg)==set(map(str,large)) and all(PrimeRegistry({k:v})(int(k)) for k,v in reg.items())
    pool.update(reg);pool_path.write_text(json.dumps(pool,separators=(',',':')),encoding='ascii')
assert all((BASE(p) or PrimeRegistry({str(p):pool[str(p)]})(p)) if p>=2**64 else prime64(p) for p in out)
print(key, sorted(out),flush=True)
for pattern in sys.argv[2:]:
    for fn in W.glob(pattern+'.seed'):
        for suffix,select in (('allow',lambda x:x>=2**64),('hints',lambda x:75000<x<2**64)):
            f=fn.with_suffix('.'+suffix);old=set(map(int,f.read_text().split()));vals=old|set(filter(select,out));f.write_text(''.join(f'{n}\n' for n in sorted(vals)),encoding='ascii',newline='\n')
