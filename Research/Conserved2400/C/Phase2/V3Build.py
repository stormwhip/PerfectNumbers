from pathlib import Path
import sys,json,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *
L=HERE/'LocalTool'
def candidates():
 vs,es,ck=emitgraph();vs=set(vs);raw=json.loads((HERE/'NextHints.json').read_bytes());edges=set();ls=set()
 for k,re in raw.items():
  z,d=map(int,k.split(':'));assert z in vs and prod(a**h for a,h in re['factors'])==dict(blocks(z,d-1))[d]
  for a,h in re['factors']:
   if a in (p,s,t,19,z):continue
   if a in vs or a<2**64 and C.pc.prime64(a):edges.add((a,z))
   elif a.bit_length()<1500 and sp.isprime(a):ls.add(a);edges.add((a,z))
 return sorted(edges),sorted(ls)
if __name__=='__main__':
 es,pr=candidates()
 if sys.argv[1]=='build':
  (L/'V3.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join(f'print("CERT ",{z}," ",primecert({z}));' for z in pr)+'\nquit;\n');print('targets',len(pr),'edges',len(es),flush=True)
 else:
  db={}
  for line in (L/'V3.txt').read_text().splitlines():
   if line.startswith('CERT '):
    _,k,data=line.split(' ',2);n=z=int(k);rows=json.loads(data)
    for row in rows:assert row[0]==z;z=C.pc.level(*row)
    assert C.pc.prime64(z);db[n]=rows
  vs=set(emitgraph()[0]);es=[(a,b) for a,b in es if a in vs or a in db or a<2**64 and C.pc.prime64(a)];(HERE/'V3.json').write_text(json.dumps({'ec':db,'edges':es}));print('verified',len(db),'edges',len(es))
