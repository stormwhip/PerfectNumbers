"""Attack WHOLE f=1 with fixed Euler T (or named secondary exact rows). This is discovery and may fail; no claimed consequence until offline replay."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));import Grow as g
if __name__=='__main__':
 f=int(sys.argv[1]);orig=g.prep
 def prep(f,k,ex=None):
  if k:return orig(f,k,ex)
  pk=[(7,34),(g.A.T,f)];s=g.A.C.State(pk,absent=g.A.mask(pk));tr=next(a['tree'] for a in g.A.old['records'] if a['f']==52);g.A.Cross.tr=tr;rt,ed=g.A.Cross.graph(s);rt=sorted(set(rt)|{p for p in g.A.FACT[f]+g.A.ROOT+g.A.SMALL if p not in s.rows and not s.D%p});ed=[(p,z) for p,z in ed if p not in rt];return pk,s,rt,ed
 g.prep=prep;g.main(f,0)
