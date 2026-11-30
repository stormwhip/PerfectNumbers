"""Try strengthening the anchor for residual singleton 7:12 vQ=42 / 173^6 with the square root=3 exact outgoing split."""
from pathlib import Path
import json,sys,gzip
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
from Seven12 import prefix
from fractions import Fraction
from Leaf import sig

def run(f,j):
 d=json.loads(gzip.decompress((H.parents[1]/'UnifiedEvening2400/B'/f'Tail7-{j}.json.gz').read_bytes()));P=prefix(42,j,0);s=A.C.State(P);K={p for p in A.SMALL if not s.D%p};print('K',len(K),*sorted(K),flush=True)
 for a in (6,8,10,16,32,64,96):
  i=Fraction(A.prod(sig(p,e) for p,e in P),s.X)*Fraction(sig(3,a),3**a)*A.prod(Fraction(sig(p,2),p*p) for p in K if p!=3);print(a,float(i),flush=True)
if __name__=='__main__':run(42,6)
