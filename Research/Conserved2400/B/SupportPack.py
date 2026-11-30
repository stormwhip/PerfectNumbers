"""Hint extractor: enumerate small forced support branches and select witnesses. Output is checked separately by EndpointSeal."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from AbEndpoint import *
from sympy import factorint

def make(ps):
 # For small mandatory roots, collect factors of feasible first exponents, then help their children. Never assume prime without replay.
 ban=3*5*bad*23*29*37*41;out={};parents=list(ps);done=set()
 for d in range(2):
  nxt=[]
  for p in parents:
   if p in done:continue
   done.add(p)
   for h in range(2,37 if d==0 else 9,2):
    n=(p**(h+1)-1)//(p-1)
    if gcd(n,ban)>1:continue
    for t in factorint(n,limit=500).keys():
     t=int(t)
     if t<2**64 and t not in out and t not in ps and t!=p and prime(t):
      out[t]=p
      if t<10**12:nxt.append(t)
  parents=nxt
 return out
if __name__=='__main__':
 ps=[47,61,67,73,79,89,43,59,83,97,101,103,107,109,113,127,131,137,139,149,151,157];out=make(ps);print('hints',len(out));(HERE/'Extra4.json').write_text(json.dumps(list(out.items()),separators=(',',':')))
