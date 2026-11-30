"""Force exact minima shared across all ordinary branches using distinct-row incoming valuations, keeping every independent source. Monotone least-fixed-point semantics: increase mandatory valuations only if every admissible exponent contributes. Includes exact local abundance barriers."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from Indiv import graphmode

def probe(n,mode,extra=(),mask=1):
 rows,T=state_rows()[n];ps=[z for j,z in enumerate(SM) if mask>>j&1];ab=[z for z in SM if z not in ps];st=C.State(rows+list(extra),present=ps,absent=ab);vs,es,ck=graphmode(mode);roots=[z for z in vs if st.D%z==0 and z not in st.rows and z not in st.bad];roots=sorted(set(roots)|set(ps));base=prod(z**(max(1,V(st.D,z))+(max(1,V(st.D,z))%2)) for z in roots);return st.S,st.X,roots,base

def small3(n,extra=(),mode='mask10'):
 rr,T=state_rows()[n];st=C.State(rr+list(extra));assert st.D%3==0 and (5+1)%T and st.S*sig(3,2)*sig(5,2)>2*st.X*3**2*5**2
 # A present base >=3 with exact exponent must avoid absent5 (and banned19). Split 3 by full domain if indicated, counting compatible 3 exponents above supplied floor. Enumeration not a proof until all returned branches individually close.
 h=V(st.D,3);f=h+h%2;res=[]
 while st.base*3**(f-h)<=B:
  if sig(3,f)%5 and sig(3,f)%19 and sig(3,f)%s:
   tmp=C.State(st.rows.items() if False else rr+list(extra)+[(3,f)],absent=[5]);
   if not tmp.conflict and tmp.base<=B and tmp.S<=2*tmp.X:res.append(f)
  f+=2
 return res
