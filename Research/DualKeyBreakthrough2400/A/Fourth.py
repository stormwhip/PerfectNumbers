"""True fourth-pivot domain with monotone bare-power tail, then independent forests for every exact value and every necessary present/absent case."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Nested import *
@cache
def bank(name):
 d=json.loads((H/name).read_bytes());ck=A.Recheck(d['ecpp'],{});ps=set(d['primes']);assert all(ck.prime(p) for p in ps);small=context()[2];return d,lambda p:p in ps or p in small or historical_prime(p)

def checkfour(name,key,only=None):
 d,ck=bank(name);v=d['rows'][key];pk=prefix(key);z=v['z'];assert ck(z);opts,tail=A.child_domain(pk,(19,),z);assert tail==v['tail'] and set(opts)==set(v['powers']);stats=[]
 for j,row in v['powers'].items():
  if only is not None and j!=str(only):continue
  fixed=opts[j];pool=row['pool'];assert len(set(pool))==len(pool) and all(ck(p) and p!=19 and p not in dict(fixed) and p not in row['forced'] for p in pool);cases=row['cases'];assert set(cases)=={str(m) for m in range(1<<len(pool))}
  for ss,c in cases.items():
   m=int(ss);pos={p for i,p in enumerate(pool) if m>>i&1};stats.append(one(fixed,row['forced'],c,pos,set(pool)-pos,ck))
 print('FOURTH PASS',key,only if only is not None else '*',min(stats,default=2401),flush=True)
if __name__=='__main__':
 assert __debug__
 for name in json.loads((H/'Boost2.json').read_bytes()).get('fourths',[]):
  d,_=bank(name)
  for key in d['rows']:checkfour(name,key)
