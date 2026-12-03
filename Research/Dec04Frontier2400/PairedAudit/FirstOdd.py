"""Independent entire f=1 impossibility, from TWO exact rows only."""
from pathlib import Path
import sys
from math import isqrt
sys.path.insert(0,str(Path(__file__).resolve().parent));from Owners import reg

def proof(verbose=False):
 T=(19**31-1)//18;r=327689;odd=40961;assert reg(T) and T%4==1 and all(n%p for n in (r,odd) for p in range(2,isqrt(n)+1));assert r-1==8*odd and T%r and (T+1)%r==0 and (T+1)%(r*r)!=0
 cap=10**2400//(19**30*T);length=cap.bit_length()+1;assert r>length and odd>length
 # Any contributor is ordinary since T occurs to the first power. If s=0,1 mod r, its sigma is 1,e+1 mod r; otherwise its order divides gcd(e+1,r-1). Since e+1 is odd and <40961, that gcd is 1.
 if verbose:print('PASS entire f1',r,odd,length,flush=True)
 return True
if __name__=='__main__':proof(True)
