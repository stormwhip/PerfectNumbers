"""Nested binary support certificate. Each internal p splits into its actual presence versus absence, with no cap on possible exponents of present p."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Split import *

def check_deep(key,rec,ck):
 pk=prefix(key);pool=rec['base'];assert len(set(pool))==len(pool) and all(ck(p) and p not in dict(pk) and p!=19 for p in pool);assert set(rec['cases'])=={str(i) for i in range(1<<len(pool))};forced=rec['forced'];assert not set(forced)&set(pool);wins=[]
 for idx,tree in rec['cases'].items():
  m=int(idx);pos0={p for i,p in enumerate(pool) if m>>i&1};neg0=set(pool)-pos0;seen=set()
  def visit(pos,neg):
   label=','.join(map(str,sorted(pos)))+';'+','.join(map(str,sorted(neg)));assert label not in seen;seen.add(label);r=tree[label]
   if 'terminal' in r:wins.append(one(pk,forced,r['terminal'],pos0|pos,neg0|neg,ck));return
   p=r['pivot'];assert ck(p) and p!=19 and p not in set(pool)|set(forced)|set(dict(pk))|pos|neg;visit(pos|{p},neg);visit(pos,neg|{p})
  visit(set(),set());assert set(tree)==seen
 return min(wins)

def replay_deep(path,key):
 pack=json.loads((H/path).read_bytes());ec=A.Recheck(pack['ecpp'],{});ps=set(pack['primes']);assert all(ec.prime(p) for p in ps);small=context()[2];ck=lambda p:p in ps or p in small or historical_prime(p);print('DEEP PASS',key,check_deep(key,pack['rows'][key],ck),flush=True)
if __name__=='__main__':
 assert __debug__
 for name in json.loads((H/'Boost2.json').read_bytes()).get('deep',[]):
  for k in json.loads((H/name).read_bytes())['rows']:replay_deep(name,k)
