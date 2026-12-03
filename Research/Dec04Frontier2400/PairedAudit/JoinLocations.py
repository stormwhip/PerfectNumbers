"""Join already accepted low prices, finite high windows, bounded and unbounded internal positions by exact coordinate."""
import sys,json,gzip
from pathlib import Path
from math import prod
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from RefundGrid import run;from Domains import r31
G=H.parent/'LinearWide';C=(3229**103-1)//3228;OLD=[(61,1),(45,8),(40,10),(28,15),(16,20),(5,25),(1,27)]
def ranges(points):
 out={}
 for i,j in sorted(points):
  a=out.setdefault(i,[])
  if a and a[-1][1]==j-1:a[-1][1]=j
  else:a.append([j,j])
 return out

def compute(K,cap,internalK=None,rebated=False,reserve=8):
 internalK=K if internalK is None else internalK;assert internalK>=K
 from Bounded import inventory
 pos={(i,j) for i,rs in r31()['positive_q537_j_runs'].items() for l,h in rs for j in range(l,h+1)};axes={(0,j) for j in range(102)}|{(i,0) for i in range(269)};assert len(pos)==22193 and len(axes)==370
 high=set()
 for exp in ([536] if cap==536 else [536,535] if cap==535 else [536,535,cap]):
  rec=json.loads((G/(f'Paired{exp}.json' if exp>=535 else f'PairedUpper{exp}.json')).read_bytes());direct=set(map(tuple,rec.get('direct',[])));assert direct=={t for t in pos-high if 2*31**t[0]*3229**t[1]-1>=10**exp};high|=direct;ct={tuple(row['ij']) for row in rec['rows']};expect={t for t in pos-high if 1<=10**exp//(2*31**t[0]*3229**t[1])<=10**6};assert ct==expect and all(row['status']=='excluded' for row in rec['rows']);high|=ct
 exterior,d=run(K,quiet=True,positions=True,rebated=rebated)
 if internalK>K:_,d=run(internalK,quiet=True,positions=True,rebated=rebated)
 univ=(pos|axes)-high;anchors={'A':[(0,29)],'C':[(0,26),(0,27),(62,0)]};bounded={b:set() for b in d}
 for f in inventory(internalK):
  k,b,i,j,_=json.loads(gzip.decompress(f.read_bytes()));assert f.name==f'{b}-{i:03d}-{j:03d}-K{k}.json.gz'
  if k<=internalK:bounded[b].add((i,j))
 ablock={(0,j) for j in range(30)};cblock={(i,j) for i in range(64) for j in range(28) if (412*31**i*3229**j)**7<=C**2 and not any(i>=a and j>=b for a,b in OLD)}
 internal={b:{(i,j) for i,j in (univ & eligible)-d[b]-bounded[b] if not any(i>=a and j>=h for a,h in anchors[b])} for b,eligible in [('A',ablock),('C',cblock)]};remain=univ-exterior|set.union(*internal.values())
 if reserve!=8:
  assert reserve in (5,7) and rebated and K>=150 and not any(internal.values());from Grid7 import run as low
  lowset=low(K,reserve);assert not high&lowset;remain-=lowset
 return dict(positive=len(pos&remain),axis=len(axes&remain),A=len(internal['A']),C=len(internal['C']),high=len(high),low=len(univ-remain),positive_runs=ranges(pos&remain),axis_runs=ranges(axes&remain),A_runs=ranges(internal['A']),C_runs=ranges(internal['C']))
if __name__=='__main__':print(json.dumps(compute(*map(int,sys.argv[1:]))))
