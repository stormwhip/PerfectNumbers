"""Inside 2,30: 273-digit Phi31(t) ordinary block plus two valued columns 7,t. Each unlabelled ordinary true input is comparable independently to its own priced supply; compact bounds for actual fixed suffixes."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from Tariff import *
A=(7**487-1)//(6*s*t);Y=sig(t,30)

def inside():
 # All known factors of sigma(7^486),sigma(s²),sigma(t^30) mutually checked; if q≡-1 mod7,t then reciprocity excludes both A and Y. Can price BOTH disjoint anonymous demands by 1/20.
 S=sig(s,2);assert gcd(A,Y)==1 and gcd(A*Y,p*s*t*S)==1 and all(A%r[0] and Y%r[0] for r in json.loads((HERE/'TariffTable.json').read_bytes()));return len(str(A*Y)),len(str((A*Y)**10))
if __name__=='__main__':print(inside())
