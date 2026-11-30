"""Discovery-only bounded ECM. Never read by any verifier. gp/ECM provisioning is optional."""
import sys,subprocess,re,json,time
from pathlib import Path
import sympy as sp
H=Path(__file__).resolve().parent;T=77192844961;Q=369182413416614361459515514121;R=2127431041;U=2894007317630785053815399944343291;E='./Research/Conserved2400/E/Discovery/pkg';x=sp.Symbol('x')
if __name__=='__main__':
 p,d,b,curves=map(int,sys.argv[1:5]);n=int(sp.cyclotomic_poly(d,x).subs(x,p));facts=(json.loads((H/'Factors.json').read_bytes())|json.loads((H/'SixBank.json').read_bytes())|json.loads((H/'ZBank.json').read_bytes())|(json.loads((H/'LastBank.json').read_bytes()) if (H/'LastBank.json').exists() else {})).get(f'{p}:{d}',[])
 for q in facts:
  while n%q==0:n//=q
 if p==U and d==3:
  for q in (1566031,22497571):
   while n%q==0:n//=q
 assert n>1 and not sp.isprime(n);cmd=['wsl','-d','Ubuntu','--','env','LD_LIBRARY_PATH='+E+'/usr/lib/x86_64-linux-gnu',E+'/usr/bin/ecm','-c',str(curves),str(b)];r=subprocess.run(cmd,input=(str(n)+'\n').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);out=r.stdout.decode(errors='replace');print('DONE',p,d,'code',r.returncode,'matches',re.findall(r'.*(?:factor|Factor|cofactor).*',out)[-6:],flush=True);(H/f'ECM-{p}-{d}-{b}.txt').write_text(out)
