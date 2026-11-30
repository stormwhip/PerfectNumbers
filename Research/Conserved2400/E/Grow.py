"""Grow donor52 on the actual minimum witness after named factors were promoted. Accept using only GrowCheck.py; sympy and GP are discovery only."""
from pathlib import Path
import sys,json,subprocess
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
from FastForest import FastForest
import sympy as sp
from functools import cache
from math import prod
@cache
def factors(c):
 if sp.isprime(c):return [c]
 try:return [int(q) for q in sp.factorint(c,limit=100000 if '--strong' in sys.argv else 10000) if c%int(q)==0 and sp.isprime(q)]
 except ValueError:return [] # SymPy's factor_cache rejects some partial composite trial divisors. Omit, never use as evidence.
def prep(f,k,with_extra=None):
 pk=A.child_domain([(7,34),(A.T,f)],(19,),A.Q[f])[0][str(k)]
 if with_extra:pk=A.child_domain(pk,(19,),with_extra[0])[0][str(with_extra[1])]
 s=A.C.State(pk,absent=A.mask(pk));tr=next(a['tree'] for a in A.old['records'] if a['f']==52);A.Cross.tr=tr;rt,ed=A.Cross.graph(s);rt=sorted(set(rt)|{p for p in A.FACT[f]+A.ROOT+A.SMALL if p not in s.rows and not s.D%p});ed=[(p,z) for p,z in ed if p not in rt];return pk,s,rt,ed

def main(f,k,ex=None):
 configure('NextBank.json','NextChains.json');pk,s,rt,ed=prep(f,k,ex);head=128;ff=FastForest(s,rt,ed,head,record=True);used=set();extra=[]
 for step in range(45):
  a,m=ff.lower();print('GROW',f,k,step,len(str(a))-1,len(extra),flush=True)
  if a>A.B:break
  edges=[]
  for z,h,c in list(ff.witness(m)):
   if c<3 or (z,c) in used:continue
   used.add((z,c));
   for q in factors(c):
    if q not in ff.V and q not in s.rows and q not in s.bad and q%2 and q not in dict(edges) and len(str(q))<300:edges.append((q,z))
  if not edges:break
  for q,z in edges:ff.add_owner(q,z);extra.append([q,z])
 if a>A.B:
  path=H/('Growth-%d-%d'%(f,k)+('-%d-%d'%ex if ex else '')+'.json');big=sorted({q for q,z in extra if q>=2**64});gp='./Research/Conserved2400/E/Discovery/pkg/usr/bin/gp-2.17';cmd='default(parisizemax,1000000000);\n'+''.join('print(primecert(%d));\n'%p for p in big);r=subprocess.run(['wsl','-d','Ubuntu','--',gp,'-fq'],input=cmd,capture_output=True,text=True,encoding='ascii',errors='replace',check=True);rows=[json.loads(x) for x in r.stdout.splitlines() if x.startswith('[[')];assert len(rows)==len(big);path.write_text(json.dumps({'f':f,'k':k,'ex':ex,'extra':extra,'ecpp':{str(a[0][0]):a for a in rows},'head':head},separators=(',',':'))+'\n');print('CANDIDATE',f,k,flush=True)
if __name__=='__main__':
 f,*ks=map(int,sys.argv[1:]);
 for k in ks:main(f,k)
