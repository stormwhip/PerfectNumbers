"""Necessary 5/13 support, mixed cuts and arithmetic role constraints on explicit H5 co-pivots, without falsely assuming generic graph endpoints are absent."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from FinalTriads import get_pairs
from DeepSieve import *
from math import prod
from functools import lru_cache
import gzip,hashlib
# For the cheap initial masks, a named true square support x=5 or 13, if present simultaneously leads to overabundance. Need study both alternatives: add 5 or 13 as banned in each row, respecting high/Euler role if it is the absent one.
# Cost method does NOT require 3 exact power, uses 3/(3−1). Use coupled H=5 ranked lower bound when one of 5,13 absent.

def main():
 # use PairScreen bitwise arithmetic. It certifies upward weights and cap; presence of 3,13,5 together violates I.
 assert Q(121,81)*J(13)*J(5)*Q(32,31)>2
 import PairScreen as p
 # Excluding p^1 instead of p²: if p is Euler, use smallest possible I, e.g 5^1 +13² still excessive? check below.
 # Four tests needed if Euler is 5 or 13; 13 never Euler because sigma(13^a) divisible by 7.
 assert Q(121,81)*J(13)*Q(6,5)*Q(32,31)>2 and (13+1)%7==0
 orig=p.forbidden.copy();p.cut-=p.W0
 R0=p.rs;Q0=p.qs;A0=p.allq;I0=p.iq;E0=p.qextras;B0=p.qb
 for role in ('Ordinary','Euler'):
  if role=='Euler':
   p.qs=p.rs;p.iq={x:i for i,x in enumerate(p.qs)};p.allq=(1<<len(p.qs))-1;p.qb={};p.qextras=[]
   for i,x in enumerate(p.qs):p.add(p.qextras,1<<i,p.WH[x]-p.W.get(x,0))
  nbytes=(len(p.qs)+7)//8;src=p.outdir/('H5'+role+'.gz');raw=gzip.decompress(src.read_bytes());dest=p.outdir/('H5X'+role+'.gz');st=0;genR=0;genQ=0;rows=0;both=0
  with dest.open('wb') as fd,gzip.GzipFile(filename='',fileobj=fd,mode='wb',mtime=0) as z:
   for i,r in enumerate(p.rs):
    m=int.from_bytes(raw[i*nbytes:(i+1)*nbytes],'little');out=0
    if m:
     for f in (5,13):
      if r==f:continue
      # add absence at f but do not let p.W subtraction assume that old source allowed if it IS the absent Euler; mask it explicitly.
      p.forbidden=orig|{f};m1=p.solve(r)
      if f in p.iq:m1&=~(1<<p.iq[f]);out|=m1
     out&=m
    z.write(out.to_bytes(nbytes,'little'));st+=out.bit_count();rows+=bool(out);genQ+=bool(out&1)
    if not r:genR=out.bit_count()
  print('tight',role,'count',st,'rows',rows,'generic r,q',genR,genQ,flush=True)
if __name__=='__main__':main()
