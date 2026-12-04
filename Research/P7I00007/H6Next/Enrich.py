"""Collect probable-prime cofactor hints for optional independent ECPP generation."""
import sys,json
from pathlib import Path
from sympy import isprime
sys.path.insert(0,str(Path(__file__).resolve().parent));import Engine as X
H=X.H; stage=H/'.scratch'; keys={}
for b,ps in X.PREF.items():
 for i,j in ps:
  f=X.forest(b,((X.A,i),(X.Y,j)),True)
  if not f:continue
  v,z=f.lower()
  if v>X.B:continue
  for q,e,c in list(f.witness(z))+[(X.A,i,1),(X.Y,j,1)]:
   key=f'{q} {e}'; n=X.C.nonsupport(X.C.sig_odd(q,e),X.prod(X.BOOK['hints'].get(key,[])))
   if n>2**64 and n.bit_length()<2500 and isprime(n) and not X.prime(n):keys[n]=key
print('ECPP candidates',[(len(str(n)),k) for n,k in keys.items()]);(stage/'Pending.json').write_text(json.dumps(keys));(stage/'many.gp').write_text('default(parisizemax,2000000000);default(nbthreads,3);\n'+''.join(f'write(".scratch/chain{idx}.json",primecert({q}));\n' for idx,q in enumerate(keys))+'quit\n')
