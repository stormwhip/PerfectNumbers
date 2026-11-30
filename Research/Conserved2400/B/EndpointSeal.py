"""Replay accepted inner-emitter, no-five, s=856 role cells, with deterministic exact graph checks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from AbEndpoint import dual
W={0:(1600,'merge',0,2545),1:(1600,'merge',0,2450),2:(1600,'all',0,2411),3:(1600,'all',0,2511),4:(8000,'new',200,2434),5:(1600,'all',0,2524),6:(1600,'all',0,2544),7:(3600,'merge',200,2456),8:(6000,'merge',200,2404),9:(6000,'merge',200,2446),10:(3600,'merge',200,2415),11:(11000,'new',500,2453)}
if __name__=='__main__':
 assert __debug__
 for i in (list(map(int,sys.argv[1:])) or list(W)):
  lam,mode,t,old=W[i];z,n=dual(i,lam,mode,top=t);assert z>=old>2400;print('856 internal no-five',i,z,n,flush=True)
