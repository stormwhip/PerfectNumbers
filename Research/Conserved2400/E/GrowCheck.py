"""Strict optional propagation certificates: no FastForest, no sympy, no GP, no network, no discovery code."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *

def verify(f,k,ex=None):
 pk=A.child_domain([(7,34),(A.T,f)],(19,),A.Q[f])[0][str(k)]
 if ex:assert A.check(ex[0]);pk=A.child_domain(pk,(19,),ex[0])[0][str(ex[1])]
 s=A.C.State(pk,absent=A.mask(pk));assert not s.conflict
 t=next(a['tree'] for a in A.old['records'] if a['f']==52);A.Cross.tr=t;rt,ed=A.Cross.graph(s);rt=sorted(set(rt)|{p for p in A.FACT[f]+A.ROOT+A.SMALL if p not in s.rows and not s.D%p});ed=[(p,z) for p,z in ed if p not in rt];rec=json.loads((H/('Growth-%d-%d'%(f,k)+('-%d-%d'%ex if ex else '')+'.json')).read_bytes());assert (f,k)==(rec['f'],rec['k']);hd=rec['head'];ck=A.cache(A.Recheck(rec['ecpp'],{}).prime);tested={q for q,z in rec['extra']};ed+=rec['extra'];A.C.validate_forest(s,rt,ed,hd,lambda p:ck(p) if p in tested else A.check(p));a=A.C.Forest(s,rt,ed,hd).lower()[0];b=A.exact_absence_bound(pk,rt,ed,hd,s.bad,A.B);assert min(a,b)>A.B;print('GROW PASS',f,k,len(tested),len(str(a))-1,len(str(b))-1,flush=True)
if __name__=='__main__':
 assert __debug__;configure('NextBank.json','NextChains.json');f,*ks=map(int,sys.argv[1:]);
 for k in ks:verify(f,k)
