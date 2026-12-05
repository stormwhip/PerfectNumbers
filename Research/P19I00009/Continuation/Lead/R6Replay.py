"""Replay four-target cap proof using GMP exact modular powering and integer roots."""
import sys,json,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
try:import gmpy2
except ImportError:gmpy2=None
import R6FourPrices as V
import R6CapPrices as W
from functools import cache
from H1ZeroMarketPositive import floor_root as original_root
@cache
def root(n,k):
    r=original_root(n,k) if gmpy2 is None else int(gmpy2.iroot(n,k)[0]);assert r**k<=n<(r+1)**k;return r

def power(a,b,m):return pow(a,b,m) if gmpy2 is None else int(gmpy2.powmod(a,b,m))
V.pow=W.pow=power;V.floor_root=root
# Only prescribed exact Fermat rejections are used for reproducible counts.
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('es',type=int,nargs='*',default=[6,10,12]);p.add_argument('--L',type=int,default=151);p.add_argument('--K',type=int,default=4096);a=p.parse_args();print(json.dumps(W.check(a.es,a.L,a.K)),flush=True)
