"""Fast fresh factor discovery for the few high d not in the archived five family; exact verifier consumes only <2^64 witnesses / exact divisibility."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from PositiveLedger import *
from sympy import factorint
if __name__=='__main__':
 out={}
 for d in sorted(set(INNER+OUTER)):
  S=(5**(d+1)-1)//4;new=[]
  for k in range(3,d+2,2):
   if (d+1)%k==0:
    a=(5**k-1)//4
    try:fs=factorint(a,limit=12000)
    except ValueError:continue
    new+= [int(p) for p in fs if p<2**64 and prime(int(p)) and S%p==0]
  out[d]=sorted(set(new));print(d,len(out[d]),flush=True)
 (HERE/'FiveSmall.json').write_text(json.dumps(out,separators=(',',':')))
