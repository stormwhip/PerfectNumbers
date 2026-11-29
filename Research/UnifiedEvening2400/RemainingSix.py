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
 # Post-grid certificate. The same strict overabundance already occurs at a
 # common ancestor of three of the six tips, BEFORE choosing the terminal prime.
 from fractions import Fraction
 prefix=[(19,358),(38518547,2),(1491133067,2),(8584856467150423,2),(53059582837706587762815101677,2),(406637919615105667311404231985953659991905147,4)]
 S=prod((p**(e+1)-1)//(p-1) for p,e in prefix);support=(3,7,11,37,181)
 assert all(S%p==0 and all(p%d for d in range(2,p) if d*d<=p) for p in support)
 assert not set(support)&set(dict(prefix));assert all(p%4==3 for p in (3,7,11))
 # Ordinary 3,7,11 require at least two copies. At 37 and 181 even the
 # linear factor (1+1/p) suffices. No assumption about which prime is Euler.
 I=Fraction(20,19)*prod(Fraction(p*p+p+1,p*p) for p in (3,7,11))*prod(Fraction(p+1,p) for p in (37,181));assert I==Fraction(4880720,2431011)>2
 survivors=[];removed=[]
 for path,w in grid['last_children']['2,2'].items():
  rows=[(19,358),(38518547,2),(1491133067,2)]+[tuple(map(int,part.split(':'))) for part in path.split('/')]
  out=removed if rows[:len(prefix)]==prefix else survivors
  out.extend(rows+[(w['z'],a)] for a in w['open'])
 assert len(removed)==3 and len(survivors)==3 and all(rs[-2]==(1873,2) and rs[-1][0]==463 and rs[3]==(8584856467150423,12) for rs in survivors)
 assert sorted(rs[-1][1] for rs in survivors)==[2,4,8]
 print('PASS budget for six pre-cut paths; the common forced 3,7,11,37,181 support excludes three. Only z=12 then terminal 463 at 2,4,8 survives; not a full root key.')
