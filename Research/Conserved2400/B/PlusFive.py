"""Endpoint 5 present: condition on actual exponent of 5 and re-use no-three-supply forests, plus backed exact 5-demand where feasible."""
from pathlib import Path
import sys,zipfile,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Endpoint import *
@cache
def fact5(d):
 name=f'next970/fac5/{d}.json'
 if name not in Z.NameToInfo:return ()
 data=json.loads(Z.read(name));r=tuple((int(t),e) for t,e in data['factors']);assert prod(t**e for t,e in r)==(5**(d+1)-1)//4
 return tuple(t for t,e in r if prime(t))
if __name__=='__main__':
 for n in [6,10,12,16,18,22,26,28,30,36,40,50,100,300]:print(n,fact5(n))
