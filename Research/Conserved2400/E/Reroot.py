"""Re-seed ALL nineteen true old survivors with additional previously anonymous proved primes in their exact emissions."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));import AllHeads as A,Mask as M,Support as S
from Union import scope
H=Path(__file__).resolve().parent

def configure(bank='Factors.json',chains='Chains.json'):
 F=json.loads((H/bank).read_bytes());ps={p for u in F.values() for p in u if p!=2};cc=A.cache(A.Recheck(A.old['ecpp']|json.loads((H/chains).read_bytes()),A.old['pocklington']).prime);assert all(cc(p) for p in ps)
 # The frozen functions refer to their module globals. Preserve original checker to avoid recursion.
 orig=A.check;ck=lambda p:True if p in ps else orig(p)
 for m in [A,M,S]:m.SMALL=list(m.SMALL)+sorted(ps);m.check=ck
 A.FACT[24]=sorted(set(A.FACT[24]+A.FACT[4]));return ps

def run(h,k,sp=False):
 q=A.Q[4];r=A.Q[24];opts,_=A.child_domain([(7,34),(A.T,24)],(19,),q);oo,_=A.child_domain(opts[str(h)],(19,),r);pk=oo[str(k)]
 if sp:return S.run(24,k,(3,5,11,13),rows=pk)
 return A.calc(24,k,pk)
if __name__=='__main__':
 assert __debug__;before=scope();configure()
 for h in map(int,sys.argv[1:]):
  for k in before[h]:print('NEW',h,k,run(h,k),flush=True)
