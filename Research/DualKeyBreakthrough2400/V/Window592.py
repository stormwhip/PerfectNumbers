"""Full 10^592 large windows with exhaustive orders, blocking only legitimate prime candidates. Library-independent of author window code."""
from pathlib import Path
from math import gcd, isqrt
import json,sys
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));from OrderCheck import blocked,P,S
Q=10**592-1;N=4001;small=[r for r in range(3,4000,2) if all(r%d for d in range(2,isqrt(r)+1))]
def run():
 out={'mass':[],'fermat':[],'order':[],'survive':[],'tested':0}
 for i in range(1,269):
  for j in range(1,102):
   m=P**i*S**j;lo=2*m-1;key=[i,j]
   if lo>Q:out['mass'].append(key);continue
   if lo<10**550 or lo+4*m*N<=Q:continue
   flag='fermat'
   for k in range(1,(Q+1)//(2*m)+1,2):
    q=2*m*k-1
    if gcd(k,7*11*19*P*S)>1 or any(q%r==0 for r in small) or pow(2,q-1,q)!=1:continue
    out['tested']+=1
    if not blocked(q):flag='survive';break
    flag='order'
   out[flag].append(key)
 return out
if __name__=='__main__':
 assert __debug__;o=run();print({k:len(z) if isinstance(z,list) else z for k,z in o.items()});f=v/'Window592.json'
 if '--record' in sys.argv:f.write_text(json.dumps(o,separators=(',',':'))+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==o
