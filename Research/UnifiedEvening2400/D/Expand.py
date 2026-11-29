"""Discovery only. Add short bounded-factor excursions outside the 30000 window."""
from sympy import factorint,isprime
from pathlib import Path
from collections import deque
import json
P=Path(__file__).resolve().parent
D={int(k):v for k,v in json.loads((P/'Edges.json').read_text()).items()}; Q=deque([(x,0) for x in range(5,30000) if isprime(x)]); seen=set(); stop={3,7,11,19,31,3229}
while Q:
 x,d=Q.popleft()
 if x in seen|stop: continue
 seen.add(x)
 if d>=5 or x.bit_length()>58:continue
 v=sorted(int(y) for y in factorint(x*x+x+1,limit=1000,use_rho=False,use_pm1=False) if y.bit_length()<=64 and isprime(y) and y not in {3,31,3229})
 D[x]=sorted(set(D.get(x,[]))|set(v));Q.extend((y,d+1) for y in v)
for path in [[41,1723,990151,2212009,7]]:
 for x,y in zip(path,path[1:]):
  assert isprime(x) and (x*x+x+1)%y==0
  D[x]=sorted(set(D.get(x,[]))|{y})
(P/'Expanded.json').write_text(json.dumps({x:y for x,y in D.items() if y},separators=(',',':'))+'\n');print(len(seen),len(D))
