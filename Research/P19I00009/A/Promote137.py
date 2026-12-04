"""Seal newly discovered true divisors of exact 137^e rows, then add search hints."""
from pathlib import Path
from math import prod
import json
import subprocess
import sys
import sympy
from Scope import HERE, BASE, cases
from BigPrime import PrimeRegistry, prime64

W = HERE / 'Work'
LOW='/mnt/e/PerfectNumbers/.agents/worktrees/research-dec04-2400/Research/Dec04Frontier2400/LowKeys/Work'
GP=f'{LOW}/pari/usr/bin/gp'
prime_candidates = {}
for p in W.glob('Phi137-??.ecm'):
    e = int(p.stem.rsplit('-', 1)[1])-1
    vals = list(map(int,p.read_text().split()))
    n = int(p.with_suffix('.input').read_text())
    assert prod(vals)==n and (137**(e+1)-1)//136 % n==0
    for suffix in ('.deep.ecm', '.tail1.ecm', '.tail2.ecm', '.deep.tail1.ecm', '.deep.tail2.ecm'):
        deep = p.with_suffix(suffix)
        if deep.exists():
            more = list(map(int, deep.read_text().split()))
            if len(more)>1 and prod(more) == vals[-1]:
                vals[-1:] = more
    out=set()
    for v in vals:
        if sympy.isprime(v):out.add(v)
        elif v<10**18:out.update(q for q in sympy.factorint(v) if sympy.isprime(q))
    prime_candidates[e] = sorted(out)
wanted={p for ps in prime_candidates.values() for p in ps if p>=2**64 and not BASE(p)}
reg={}
if wanted:
    cmd='default(parisizemax,1000000000); default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in sorted(wanted))
    out=subprocess.run(['wsl','-d','Ubuntu','--',GP,'-fq'],input=cmd.encode(),capture_output=True,check=True).stdout
    reg={str(c[0][0]):c for line in out.splitlines() if line.startswith(b'[[') and (c:=json.loads(line))}
    assert set(reg)==set(map(str,wanted)) and all(PrimeRegistry({k:v})(int(k)) for k,v in reg.items())
assert all((str(p) in reg or BASE(p)) if p>=2**64 else prime64(p) for ps in prime_candidates.values() for p in ps)
print(json.dumps(prime_candidates,sort_keys=True),flush=True)
for name,s,_ in cases():
    if 'I' not in name:continue
    e=int(name.rsplit('I',1)[1]);p=prime_candidates.get(e,())
    for suffix,select in (('allow',lambda x:x>=2**64),('hints',lambda x:75000<x<2**64)):
        f=W/f'{name}.{suffix}';old=set(map(int,f.read_text().split()));vals=old|set(filter(select,p));f.write_text(''.join(f'{n}\n' for n in sorted(vals)),encoding='ascii',newline='\n')
h=W/'HistoricalRegistry.json';r=json.loads(h.read_bytes());r.update(reg);h.write_text(json.dumps(r,separators=(',',':')),encoding='ascii')
(W/'Factor137.json').write_text(json.dumps({'factors':prime_candidates,'ecpp':reg},separators=(',',':')),encoding='ascii')
