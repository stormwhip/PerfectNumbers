"""Optional GP export/decode helper. Every accepted level is rechecked by historical pure Python verifier."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
import sympy as sp
L=HERE/'LocalTool'
def labels():
 db=json.loads((HERE/'PublicHints.json').read_bytes());return sorted({a for r in db.values() for a,h in r['factors'] if a>=2**64 and sp.isprime(a) and a not in inputs('plus')[0]})
if __name__=='__main__':
 if sys.argv[1]=='build':
  (L/'Make.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join('print("CERT ",' + str(z)+ '," ",primecert('+str(z)+'));' for z in labels())+'\nquit;\n');print('GP candidates',len(labels()))
 else:
  book={};fs=(L/'GP.txt').read_text().splitlines()
  for line in fs:
   if line.startswith('CERT '):
    _,n,s0=line.split(' ',2);n=int(n);d=json.loads(s0);v=n
    for row in d:assert row[0]==v;v=C.pc.level(*row)
    assert C.pc.prime64(v);book[n]=d
  (HERE/'EC.json').write_text(json.dumps(book));print('verified chains',len(book),'offered',len(labels()))
