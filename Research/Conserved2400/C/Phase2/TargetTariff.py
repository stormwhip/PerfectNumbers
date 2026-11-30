"""Affine supply tariff with number-of-bases coupon: conditional on bounded number of exceptional cubic sources. Exact lower loss via 0-1 packing per p,t capacity, safer than summing every budget-incompatible loss."""
from pathlib import Path
import sys,json
from fractions import Fraction
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Tariff import *
@cache
def _surface(num,den,absent=()):
 c,d=486,53
 rows=json.loads((HERE/'TariffTable.json').read_bytes());groups=defaultdict(list)
 for b,i,j,h,typ in rows:
  if i>c or j>d:continue
  if typ=='hi':raise ValueError('high order path must be separately charged')
  z=isqrt(b);z=z if z*z==b else b
  if z in absent:continue
  x=Fraction((p**i*t**j)**num,b**(den*h))
  if x>1:groups[b].append((i,j,x))
 # Exact capacities. For each table row the low base only actually expends the booked i,j when assigned this own loss.
 dp={(0,0):Fraction(1)}
 for b,ops in groups.items():
  copy=dp.copy()
  for (u,v),y in dp.items():
   for i,j,x in ops:
    if u+i<=c and v+j<=d:
     k=u+i,v+j;x1=y*x
     if x1>copy.get(k,0):copy[k]=x1
  dp=copy
 surface=[[1]*(d+1) for _ in range(c+1)]
 for (i,j),m in dp.items():surface[i][j]=-(-m.numerator//m.denominator)
 for i in range(c+1):
  for j in range(d+1):surface[i][j]=max(surface[i][j],surface[i-1][j] if i else 1,surface[i][j-1] if j else 1)
 return surface
@cache
def loss_knap(c,d,num,den,absent=()):
 assert 0<=c<=486 and 0<=d<=53
 # Omitting the absent mask only loosens the upper loss; one reusable surface for all masks.
 return _surface(num,den)[c][d]
