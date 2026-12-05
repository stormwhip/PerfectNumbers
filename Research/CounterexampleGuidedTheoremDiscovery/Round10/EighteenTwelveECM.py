"""Bounded GMP-ECM on the mandatory g12 cyclotomic residue only."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run,TimeoutExpired
import sys
from time import perf_counter
from sympy import isprime

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round9'))
from AssistEighteenSearch import C,rows_at,store
from SevenEcm import ECM,LIB


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--seconds',type=int,default=180);p.add_argument('--tag',default='A');p.add_argument('--b1',type=int,nargs='+',default=[120000,200000,350000]);p.add_argument('--curves',type=int,default=250); a=p.parse_args()
    assert a.tag.isalnum() and a.seconds>0 and a.curves>0 and all(x>0 for x in a.b1)
    q,h=rows_at('12')[-1]; full=C.sigma(q,h); n=full//(443*1254553);assert n*443*1254553==full
    start=perf_counter()
    def one(b1):
        cmd=['wsl','-d','Ubuntu','--','timeout',str(a.seconds),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c',str(a.curves),str(b1)]
        try:
            cp=run(cmd,input=f'{n}\n',text=True,capture_output=True,timeout=a.seconds+6)
            status=cp.returncode;words=cp.stdout.split()
        except TimeoutExpired as e:
            status='windows-timeout'; words=(e.stdout or b'').decode().split()
        divisors=sorted({int(x) for x in words if x.isdecimal() and 1<int(x)<n and n%int(x)==0})
        found=[]
        for d in divisors:
            found.extend(p for p in (d,n//d) if isprime(p))
        data={'B1':b1,'status':status,'proper_divisors':divisors,'prime_hints':sorted(set(found))}
        print(data,round(perf_counter()-start,2),flush=True)
        return data
    with ThreadPoolExecutor(max_workers=min(4,len(a.b1))) as pool:
        rec=list(pool.map(one,a.b1))
    store(HERE/f'EighteenTwelve{a.tag}ECM.json',{'residue_bits':n.bit_length(),'parameters':vars(a),'records':rec})
    store(HERE/f'EighteenTwelve{a.tag}Factors.json',{f'{q},{h}':sorted({p for r in rec for p in r['prime_hints']})})

if __name__=='__main__': main()
