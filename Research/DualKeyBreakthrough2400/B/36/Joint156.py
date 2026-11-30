"""Both incoming targets, remove Euler row exactly; independent base and exponent monotone upper envelopes."""
import sys,json
from pathlib import Path
from fractions import Fraction as F
H=Path(__file__).resolve().parent;R=H.parents[2];sys.path.insert(0,str(R/'FinalNight2400/Three'));import Inverse156 as A
sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Three'));from Prices import *
from Emitters import certificate,inside_euler
p=1093;t=2035349;rows=((3,6),(p,156),(t,46));r0,fix,odd,X,S,D,blocks=certificate(rows);M=p**155*t**45

def run():
    e0=A.enum(p,t,155,45,2,6);loss={};
    for z,k,u,v in e0:
        rr=isqrt(z);rr=rr if rr*rr==z else z
        if rr in fix:continue
        mass=z**k
        if X*D*(mass//gcd(D,mass))>B:continue
        loss[z]=max(loss.get(z,F(1)),F(p**(2*u)*t**(6*v),mass))
    V=X*p**310*t**270/prod(loss.values(),start=F(1));print('Vfloor',floor10(V),'losses',len(loss),flush=True)
    ls=[];ext=[];classic=[]
    for i in range(156):
        for j in range(46):
            m=p**i*t**j;tar=p**(2*i)*t**(6*j);q0=2*m-1
            # All alpha: Euler linear extra and ordinary/square atoms with joint tariff. alpha=1 is a separate option but suffers same necessary inequality.
            for k in range(1,401,2):
                q=2*m*k-1
                if q<5:continue
                if V*q>B*tar:break
                # XD*q cannot be charged in general unless q known external. If c=1 & alpha>=1, do not charge it twice.
                if X*D*q>B and not any(inside_euler(q0,m,z) for c,o,z in blocks):break
                if X*D*q>B and D%q:continue
                if gcd(k,p*t*prod(BAN))>1 or any(q!=d and q%d==0 for d in SMALL) or (q.bit_length()<300 and pow(2,q-1,q)!=1):continue
                ls.append((i,j));break
            else:ls.append((i,j))
    print('open',len(ls),'of 7176',flush=True);return ls
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);v=json.loads(json.dumps(run()));path=H/'Joint156.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(v,separators=(',',':'))+'\n',encoding='utf8')
    else:assert v==json.loads(path.read_bytes())
