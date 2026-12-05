"""Additional independent certificates for e=6,12; replay all owner primalities."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6Lower import *
from R6Owners import BOOK
U=33892233445250895871985125189409208683405918624501888154779
V=931714828334351241895235249
G=3238204499316726287246566981
W=1186014250613182621
Z=1407505272400814808727474366659105738041
BOOK2={U:(38071269042314049956513803909,49109),38071269042314049956513803909:(4115369,12236687,171047),V:(279804998010239204959,),279804998010239204959:(1724647108003,),G:(6463577,5494829,744531211),Z:(1889370737,116804321,6125090467)}
H2=(*H,*EX,U,V,G,Z,198914100787,400441,118973,4984384064507,3361,4883033,11724014947,57363794205391)
def init():
 r,s,ax=setup();BOOK.update(BOOK2);reg=augment(O.owner_registry());assert all(reg(q) for q in H2);O.owner_registry=lambda:reg;return r,s,ax

def walk(rows,sc,q,deep=None):
 xs=exact_split(rows,q,E.split(rows,q));kids=[]
 for j in xs['spectrum']:
  w={**rows,q:j};t=sc+[q,j];sig=R.C.sigma(q,j)
  if sig%5==0:v=dict(scope=t,closed=True,why='forced_5')
  elif deep and j in deep:v=walk(w,t,deep[j])
  else:v=try_leaf(w,t,H2)
  kids.append(v);print(sc[6:],q,j,v['closed'],file=sys.stderr,flush=True)
 return dict(scope=sc,split=xs,leaves=kids,closed=all(k['closed'] for k in kids))
def check(e):
 r,s,ax=init();assert e in ax['open'];r[P]=e;s=s+[P,e];q={6:W,12:U,2:6125090467}[e];assert R.C.sigma(P,e)%q==0
 if e==12:assert R.C.sigma(P,e)==U*V*6944321637347251
 return walk(r,s,q,({2:G} if e==6 else {4:Z} if e==2 else {}))
if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
