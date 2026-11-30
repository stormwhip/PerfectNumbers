"""Validate a frozen selection of strict full second-axis / positive singleton third-axis claims; no discovery or log input."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
import GrowCheck as G
from SingleGrowCheck import check as singleton
from SingleVerify import verify as base_single
from Quick import known

def run(which=None):
 d=json.loads((H/'CertifiedRest.json').read_bytes());base=json.loads((H/'Axis.json').read_bytes());ex=json.loads((H/'Additional.json').read_bytes());configure('NextBank.json','NextChains.json');new=0
 for z,ks in d.items():
  f=int(z);assert len(set(ks))==len(ks)
  if which and f!=which[0]:continue
  if f==712:assert set(ks)<=set(base_single()[6])
  else:
   free=set(map(int,A.child_domain([(7,34),(A.T,f)],(19,),A.Q[f])[0]))-set(known[f])-set(map(int,base[z]))-set(map(int,ex[z]));assert set(ks)<=free
  if which:
   if f!=which[0]:continue
   ks=[k for k in ks if k in which[1]]
  for k in ks:
   if f==712:singleton(k)
   else:G.verify(f,k)
   new+=1
 print('REST PASS',new,flush=True)
if __name__=='__main__':
 assert __debug__;run((int(sys.argv[1]),set(map(int,sys.argv[2:]))) if len(sys.argv)>1 else None)
