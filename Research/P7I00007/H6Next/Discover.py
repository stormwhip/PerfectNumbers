"""Optional discovery: offline factor bank, bucketed hints; not part of proof."""
from pathlib import Path
import sys,json
from functools import cache
from math import gcd,prod
from sympy import factorint,isprime,primerange,divisors,cyclotomic_poly
H=Path(__file__).resolve().parent;R=H.parents[1]
sys.path[:0]=[str(H.parent/'Low'),str(R/'AstraFinalAfternoon2400/Overnight1116')]
import Exact as E
import DiscoverForests as F
F.ECPP=R/'NightOrder/ECPP';F.REPO=R.parent
D=H/'Hints.json'; book=json.loads(D.read_bytes()) if D.exists() else {'pock':{},'hints':{}}
@cache
def prove(p):
 if p<2**64:return E.C.pc.prime64(p)
 if str(p) in E.chains or F.PC.isprime(p) or str(p) in book['pock']:return True
 if p.bit_length()>2200 or not isprime(p):return False
 fs={int(q):int(v) for q,v in factorint(p-1,limit=2000).items() if isprime(q) and prove(int(q))};f=prod(q**n for q,n in fs.items())
 if f*f<=p:return False
 rec=[]
 for q,n in fs.items():
  for a in range(2,100):
   if pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1:break
  else:return False
  rec.append([q,n,a])
 book['pock'][str(p)]=rec;return True
small=list(primerange(3,5000))
def fac(p,e):
 key=f'{p} {e}'
 if key in book['hints']:return book['hints'][key]
 fs=set();s=E.C.sigma(p,e)
 for d in divisors(e+1)[1:]:
  v=int(cyclotomic_poly(d,p)); hints=set(F.BANK.lookup(f'{p} {d}'))|{z for z in small if v%z==0}
  for z in hints:
   if z>2 and v%z==0 and prove(z):
    fs.add(z)
    while v%z==0:v//=z
  if v>1:
   if prove(v):fs.add(v)
   elif v.bit_length()<1600:
    fs.update(int(z) for z in factorint(v,limit=1000).keys() if z>2 and prove(int(z)))
 book['hints'][key]=sorted(z for z in fs if s%z==0);return book['hints'][key]
def save():D.write_text(json.dumps(book,separators=(',',':'))+'\n')
if __name__=='__main__':
 pref=json.loads((H.parent/'Low/Prefix.json').read_bytes())['6'];a,y=E.setup(6,'3')[-1]; todo=sorted({(p,e) for b in pref.values() for i,j in b for p,e in [(a,i),(y,j)]})
 for p,e in todo:print(p,e,fac(p,e),flush=True);save()
