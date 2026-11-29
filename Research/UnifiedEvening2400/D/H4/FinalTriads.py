"""H5, 3 high deterministic physical-coordinate classification. Two ways to bound named interrupters with one generic; optionally reduce to compact base incidence."""
import sys,gzip
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveTwoGraph import install29
from DeepSieve import *
from collections import defaultdict
from functools import lru_cache
from math import prod

# For generic role use the OLD graph masks as exclusion supersets. A named position in the new graph but outside the old one maps to the special zero tag.
def get_pairs():
 old=sorted((set(graph)|sm)-fixed-forbidden);rs=[0]+old
 for role,Q0 in [('Ordinary',[0]+[p for p in old if p%4==1]),('Euler',rs)]:
  nbytes=(len(Q0)+7)//8;f=Path(__file__).resolve().parent/('H5'+role+'.gz');raw=gzip.decompress(f.read_bytes());assert len(raw)==len(rs)*nbytes
  rows={}
  for i,r in enumerate(rs):
   a=int.from_bytes(raw[i*nbytes:(i+1)*nbytes],'little');inds=[]
   while a:
    k=a&-a;a-=k;inds.append(Q0[k.bit_length()-1]);
   rows[r]=inds
  yield role,rows
