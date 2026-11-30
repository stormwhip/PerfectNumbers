"""Alternative bounded CRT join via y=x+M*k; compare interval on coefficient k mod the other half modulus, no idempotents."""
from pathlib import Path
import json,sys
from math import prod,gcd,isqrt
from bisect import bisect_left,bisect_right
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));from PowerCheck import R,bins,hc

def check(o):
 ell,c,a,U=o['ell'],o['c'],o['a'],int(o['upper']);Z=hc.A if ell==269 else hc.C
 def mask(t):
  if t==2*ell:return [1]
  assert gcd(t,Z)==1 and all(t%i for i in range(2,isqrt(t)+1));w={pow(j,c,t) for j in range(1,t)};return [y for y in range(1,t) if (Z*pow(pow(y,a,t),-1,t))%t in w]
 def half(ts):
  M=prod(ts);ids=[(M//t)*pow(M//t,-1,t) for t in ts];S=[0]
  for t,m in zip(ts,ids):S=[(x+m*y)%M for y in mask(t) for x in S]
  return M,S
 u,xs=half(o['groups'][0]);w,rs=half(o['groups'][1]);assert w*u>=U;inv=pow(u,-1,w);rail=sorted(z*inv%w for z in rs);ms={t:set(mask(t)) for t in o['extra']};n=z=0
 for x in xs:
  low=-((x-R)//u);hi=(U-x)//u;shift=x*inv%w
  for offset in (-w,0,w):
   i=bisect_left(rail,low+shift+offset);j=bisect_right(rail,hi+shift+offset)
   for s in rail[i:j]:
    y=x+u*(s-shift-offset);assert R<=y<=U;n+=1
    if all(y%t in h for t,h in ms.items()):assert Z%(y**a);z+=1
 assert (n,z)==(o['candidates'],o['tested']);return z
if __name__=='__main__':
 t=json.loads((v.parent/'Theory'/('JoinedCut592.json' if '--592' in sys.argv else 'JoinedCut.json')).read_bytes());Q=10**t['exponent'];assert bins(Q)=={(o['ell'],o['c'],o['a']):int(o['upper']) for o in t['bins']};print('verified joined cutoff',t['exponent'],'bins',len(t['bins']),'exact candidate divisions',sum(check(o) for o in t['bins']))
