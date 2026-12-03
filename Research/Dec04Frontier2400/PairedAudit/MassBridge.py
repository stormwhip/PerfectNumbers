"""Validate exact direct K170/Q530 inheritance, preconditions on every priced mass hint and membership. No use of intermediate 534."""
from pathlib import Path
from hashlib import sha256
from math import gcd,prod
import sys,json
H=Path(__file__).resolve().parent;L=H.parents[1]/'ExactPricing2400/LinearPilot';sys.path.insert(0,str(L));from PairedMass import prime,BOTH_R
from Delta540 import census

def run(k,q):
 basefile=L/'Budget148Q535.json';base=json.loads(basefile.read_bytes());needle=L/f'Budget{k}Q{q}.json';d=json.loads(needle.read_bytes());assert d['prior']==sha256(basefile.read_bytes().replace(b'\r\n',b'\n')).hexdigest();hist={tuple(r['key']):r['interval'] for r in base['parts']};m=d['mass'];assert (d['k'],d['q'],m['k'],m['q'])==(k,q,k,q);r0=7900000000000
 exact=census(10**q,10**k);assert len(exact)==len(d['parts']);todo={};total=0
 for row in d['parts']:
  key=tuple(row['key']);U=exact.pop(key);assert row['power']==key[2] and row['interval']==[r0,U];interval=hist.get(key);top=min(interval[1],U) if interval else r0-1;assert not interval or interval[0]==r0;assert row['inherited']==([r0,top] if top>=r0 else None);gaps=[] if U<=top else [[top+1,U]];assert row['gaps']==gaps
  if gaps:todo[key]=tuple(gaps[0])
 assert not exact
 for test in d['tests']:
  key=tuple(test['key']);assert todo.pop(key)==(test['lo'],test['hi']) and test['result']['excluded'] and test['result']['tested']==0;total+=test['result']['candidates']
 assert not todo
 A=(31**269-1)//(30*3229);C=(3229**103-1)//3228;Q=10**q;assert max(A,C)<Q and Q**5>10**2400;book={};sat=set()
 for name in ('MassOwnersPaired.json','MassBoost.json'):
  for p,a,ss in json.loads((L/name).read_bytes()):book.setdefault((p,a),set()).update(ss)
 for (p,a),ss in book.items():
  assert a>0 and a%2==0 and prime(p) and p not in [31,3229];sig=(p**(a+1)-1)//(p-1)
  for t in ss:
   assert prime(t) and t<Q and gcd(t,A*C*31*3229)==1 and sig%t==0
   if t>=BOTH_R:sat.add(t)
 assert m['rows']==len(book) and m['outer']==len(sat) and int(m['mass']['bound'])==10**k
 print('PASS',k,q,len(book),len(sat),len(d['tests']),total,m['mass']['nodes'])
if __name__=='__main__':run(*map(int,sys.argv[1:]))
