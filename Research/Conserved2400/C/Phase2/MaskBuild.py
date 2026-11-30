from pathlib import Path
import sys,json,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *
L=HERE/'LocalTool';vs,es,ck=emitgraph(7);vs=set(vs);ls=set();ed=set()
for k,r in json.loads((HERE/'MaskHints.json').read_bytes()).items():
 z,d=map(int,k.split(':'));assert z in vs and prod(a**h for a,h in r['factors'])==dict(blocks(z,d-1))[d]
 for a,h in r['factors']:
  if a in (p,s,t,19,z):continue
  if a in vs or a<2**64 and C.pc.prime64(a):ed.add((a,z))
  elif a.bit_length()<1500 and sp.isprime(a):ed.add((a,z));ls.add(a)
if sys.argv[1]=='build':
 (L/'Mask.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join(f'print("CERT ",{z}," ",primecert({z}));' for z in sorted(ls))+'\nquit;\n');print(len(ls),flush=True)
else:
 ec={}
 for line in (L/'Mask.txt').read_text().splitlines():
  if line.startswith('CERT '):
   _,k,s0=line.split(' ',2);z=n=int(k);rr=json.loads(s0)
   for row in rr:assert row[0]==z;z=C.pc.level(*row)
   assert C.pc.prime64(z);ec[n]=rr
 (HERE/'MaskEC.json').write_text(json.dumps({'edges':sorted((a,b) for a,b in ed if a in vs or a in ec or a<2**64 and C.pc.prime64(a)),'ec':ec}));print('checked',len(ec),len(ed))
