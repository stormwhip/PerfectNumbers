"""Extend previously checked contiguous q^12 progression to the a=15/14 paid cutoff."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyQ12PrimeExtension import R25,CUT
from JointCore import *
from subprocess import run
from concurrent.futures import ThreadPoolExecutor
from time import time

LIMITS={15:3132664618244,14:19730355144495}
PREV={15:R25,14:LIMITS[15]}


def main():
    if not __debug__:raise SystemExit("Assertions must be enabled")
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--level',type=int,default=15);p.add_argument('--scanner',required=True);p.add_argument('--workers',type=int,default=1);p.add_argument('--part',type=int,nargs=2,metavar=('FIRST','LAST'));p.add_argument('--run-bound',action='store_true');a=p.parse_args();assert a.level in LIMITS and 1<=a.workers<=4
    assert Z==C.sigma(q,12) and Z%2 and Z%13 and gcd(Z,q-1)==1 and isqrt(Z)**2!=Z
    lim=LIMITS[a.level];initial=(PREV[a.level]-1)//26+1;last=(lim-1)//26;step=2000000000
    if a.part:
        lo,hi=a.part
        assert initial<=lo<=hi<=last
        initial,last=lo,hi
    target=str(Path(a.scanner).resolve());chunks=[(lo,min(lo+step-1,last)) for lo in range(initial,last+1,step)]
    assert chunks[0][0]==initial and chunks[-1][1]==last and all(y+1==z for (_,y),(z,_) in zip(chunks,chunks[1:]))
    def scan(t):
        lo,hi=t;sec=min(2400,int(CUT-time())-5) if a.run_bound else 2400
        if sec<1:raise RuntimeError('07:20 cutoff')
        cp=run([target,str(lo),str(hi),str(sec)],input=f'{Z}\n{q}\n',capture_output=True,text=True,timeout=sec)
        assert cp.returncode==0,(cp.returncode,cp.stdout,cp.stderr)
        s=cp.stdout.strip().split();assert len(s)==4 and s[:3]==['PASS',str(lo),str(hi)] and 0<int(s[3])<=hi-lo+1
        print('PASS q12 rough extension chunk',a.level,lo,hi,int(s[3]),flush=True);return int(s[3])
    with ThreadPoolExecutor(max_workers=a.workers) as e:counts=list(e.map(scan,chunks))
    if a.part:print('PASS partial range only',initial,last,'prime tests',sum(counts),flush=True)
    else:print('PASS roughness extension',PREV[a.level],lim,'prime tests',sum(counts),'requires prior range through',PREV[a.level],flush=True)

if __name__=='__main__':main()
