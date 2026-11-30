"""Transfer the finite abundance fee, with separate fixed set and valuation cap for each root."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Abundance as A
from fractions import Fraction as F
from Emitter import gcd,isqrt,R
def run(e,all_exp,K):
    X=31**e;Z=(31*X-1)//30;A.fixed={31};A.caps={31:e};A.I=F(Z,X)
    assert gcd(Z,e+1)==1 and isqrt(Z)**2!=Z
    for t in range(1+2*(e+1),R,2*(e+1)):assert Z%t
    A.bound(K,all_exp)
    print('root',e,'universal' if all_exp else 'q>1e8','L floor',len(str(X*Z))-1,'improved',len(str(X*Z*10**K))-1,flush=True)
if __name__=='__main__':
    assert __debug__;run(int(sys.argv[1]),sys.argv[2]=='all',int(sys.argv[3]))
