"""Alternative CRT: derive residues by listing powers; solve y = 1 mod 2ell via coefficient coordinates. All cutoffs arithmetic."""
from pathlib import Path
from math import gcd,isqrt
import sys,json
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));import HeadCheck as hc
R=hc.R=10**11+1;B=10**2400;X=31**268*3229**102;K=10**56

def bins(Q):
 dct={};assert 2*hc.L*Q**2>3*B and Q>max(hc.A,hc.C,1000)
 for ell,Z in [(269,hc.A),(103,hc.C)]:
  for c in range(1,1000):
   if R**(c+1)>Z:break
   for h in range(c+c%2,1000,2):
    if X*Q*R**h>B:break
    for a in (1,2):
     if a==2 and c%2==0:continue
     for d in [n for n in range(3,h+2,2) if (h+1)%n==0]:
      r=hc.minr(Q,hc.deg(d));u=Z//r**c if a==1 else isqrt(Z//r**c)
      if u>=R and hc.L*Q*K*R**(3-a)*r**(h-c)<=B:dct[ell,c,a]=max(u,dct.get((ell,c,a),0))
 return dct

def check(row,Q):
 l,c,a=row['ell'],row['c'],row['a'];Z=hc.A if l==269 else hc.C;step=2*l;U=int(row['upper']);lower=(R-1+step-1)//step;upper=(U-1)//step;mods=row['primes']+row['extra'];assert len(set(mods))==len(mods)
 def allowed(t):
  assert Z%t and gcd(t,step)==1 and all(t%j for j in range(2,isqrt(t)+1));powers={pow(j,c,t) for j in range(1,t)};return {k for k in range(t) if Z%t in {(j*pow(1+step*k,a,t))%t for j in powers}}
 masks={t:allowed(t) for t in mods};acc=[0];M=1
 for t in reversed(row['primes']):
  out=[]
  for x in acc:
   for k in masks[t]:
    z=x+M*((k-x)*pow(M,-1,t)%t)
    if z<=upper:out.append(z)
  M*=t;acc=out
 for x in acc:
  for k in range(lower+(x-lower)%M,upper+1,M):
   if all(k%t in masks[t] for t in row['extra']):
    y=1+step*k
    if Z%(y**a)==0:
     n=Z//y**a;lo,hi=1,1<<((n.bit_length()+c-1)//c)
     while hi-lo>1:
      m=(lo+hi)//2
      if m**c<=n:lo=m
      else:hi=m
     assert lo**c!=n and hi**c!=n
if __name__=='__main__':
 data=json.loads((v.parent/'Theory/PowerCofactor.json').read_bytes());Q=10**data['cutoff'];b=bins(Q);assert b=={(o['ell'],o['c'],o['a']):int(o['upper']) for o in data['bins']};[check(o,Q) for o in data['bins']];print('verified all cofactor bins',b, 'cutoff', data['cutoff'])
