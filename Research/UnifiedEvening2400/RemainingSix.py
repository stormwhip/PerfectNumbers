"""Exact, factorization-independent LCM budget on the six surviving (19,358) paths.
This constructs bounds, not exclusions. Used to prioritize the next search.
"""
from pathlib import Path
from math import prod,gcd
import json
H=Path(__file__).resolve().parent
if __name__=='__main__':
 if not __debug__:raise ValueError('no -O')
 grid=json.loads((H/'TwoPivots/Ledger.json').read_bytes());assert grid['open']['19']==[[2,2]]
 B=10**2400; result=[]
 for path,z in grid['last_children']['2,2'].items():
  prefix=[(19,358),(38518547,2),(1491133067,2)]+[tuple(map(int,part.split(':'))) for part in path.split('/')]
  for a in z['open']:
   rows=prefix+[(z['z'],a)]; assert len(rows)==len(dict(rows)) and all(not e%2 for _,e in rows)
   X=prod(p**e for p,e in rows);S=prod((p**(e+1)-1)//(p-1) for p,e in rows);D=S//gcd(X,S);assert gcd(D,X)==1 and X*D<=B;L=X*D
   rem=B//L;fq=len(str(rem))-1;assert rem<10**(fq+1);result.append((z['z'],a,len(str(L))-1,fq));print(result[-1])
 assert sorted(result)==sorted([(463,2,2006,393),(463,4,2018,381),(463,8,2038,361),(2307801933127,2,1993,406),(2307801933127,4,2042,357),(829,2,2123,276)])
 print('PASS conditional compulsory budgets for six full paths; no new closure.')
