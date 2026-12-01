"""Cold exact progression-prime sieve for the q^12 (25,10) extension."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from JointCore import *
from Q12External import ext
from subprocess import run
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone,timedelta
from hashlib import sha256

R25=1023003350461
CUT=datetime(2026,12,2,7,20,tzinfo=timezone(timedelta(hours=8))).timestamp()

def main():
    if not __debug__: raise SystemExit("Assertions must be enabled")
    import argparse,time
    p=argparse.ArgumentParser();p.add_argument('--scanner',required=True);p.add_argument('--workers',default=1,type=int);p.add_argument('--run-bound',action='store_true');a=p.parse_args();assert 1<=a.workers<=4
    assert Z==C.sigma(q,12) and Z%2 and Z%13 and gcd(Z,q-1)==1 and isqrt(Z)**2!=Z
    old=load(HERE/'JointLevelsLarge.json');prior=set(map(tuple,old['remaining']));assert (25,10) in prior and len(prior)==207
    assert domain(25,10,R25) and not domain(25,10,R25+1)
    last=(R25-1)//26;assert last==39346282710
    # Disjoint contiguous chunks, covering the entire candidate progression.
    step=2000000000;chunks=[(lo,min(last,lo+step-1)) for lo in range(1,last+1,step)]
    assert chunks[0][0]==1 and chunks[-1][1]==last and all(v+1==x for (_,v),(x,_) in zip(chunks,chunks[1:]))
    target=str(Path(a.scanner).resolve())
    def scan(t):
        lo,hi=t;sec=min(2400,int(CUT-time.time())-5) if a.run_bound else 2400
        if sec<1:raise RuntimeError('Beijing 07:20 cutoff')
        cmd=[target,str(lo),str(hi),str(sec)];o=run(cmd,input=f'{Z}\n{q}\n',capture_output=True,text=True,timeout=sec,check=True).stdout.strip().split()
        assert len(o)==4 and o[:3]==['PASS',str(lo),str(hi)] and 0<int(o[3])<=hi-lo+1
        print('PASS exact prime sieve chunk',lo,hi,int(o[3]),flush=True)
        return int(o[3])
    with ThreadPoolExecutor(max_workers=a.workers) as e:counts=list(e.map(scan,chunks))
    left=prior-{(25,10)};assert len(left)==206
    extset={(x,y) for x,y in left if not ext(x,y,R25+1)}
    oldext={(x,y) for x,y in prior if not ext(x,y,7561728053)}
    assert len(oldext)==78 and len(extset)==77 and oldext-extset=={(37,7)}
    print('PASS complete q12 prime sieve',last,'progression terms,',sum(counts),'prime tests')
    print('PASS q12 unconditional levels: 222 = 16 excluded + 206 open; external ordinary emitter remains possible in 77 of those levels.')

if __name__=='__main__':main()
