"""H=5, 3 high: prove one generic ordinary/Euler interruption and enumerate pairs of remaining named positions via bitsets (coarse)."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));import PairScreen as p
# First small graph for which the existing exact A-gcd table has been verified.
from Stripped import possible
from fractions import Fraction as Q
import gzip,hashlib

def main():
 assert possible(3,0)==1 and all(possible(x,0)==1 and (x%4!=1 or possible(x,1)==1) for x in p.U)
 # One extra generic high interrupts no graph. All coarse dual-position abundance products acquire this additional single factor.
 p.cut-=p.W0
 # Generic ordinary extra: q still Euler and both q+1 and q mod4 restrictions valid; r is the other ordinary high.
 # Generic Euler case: both remaining positions ordinary, Euler value unknown; every p.U allowed on each axis, no q+1 screen; exclude equality.
 def calc(phase):
  import time
  nbytes=(len(p.qs)+7)//8;stats={'pairs':0,'rows':0,'genericA':0,'genericB':0};zz=p.outdir/('H5'+phase+'.gz');sha=hashlib.sha256()
  with zz.open('wb') as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as z:
   for r in p.rs:
    m=p.solve(r);line=m.to_bytes(nbytes,'little');sha.update(line);z.write(line);stats['pairs']+=m.bit_count();stats['rows']+=bool(m);stats['genericA']+=bool(m&1)
    if not r:stats['genericB']=m.bit_count()
  print(phase,len(p.rs),len(p.qs),stats,sha.hexdigest(),flush=True)
 calc('Ordinary')
 p.qs=p.rs;p.iq={x:i for i,x in enumerate(p.qs)};p.allq=(1<<len(p.qs))-1;p.qb={};p.qextras=[]
 for i,x in enumerate(p.qs):p.add(p.qextras,1<<i,p.WH[x]-p.W.get(x,0))
 calc('Euler')
if __name__=='__main__':main()
