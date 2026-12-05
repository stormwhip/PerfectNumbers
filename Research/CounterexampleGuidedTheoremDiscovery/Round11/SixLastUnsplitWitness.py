"""Bounded targeted ECM and PARI on actual h72 minimizing-witness factors."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from subprocess import run,TimeoutExpired
import sys
from SixUnsplitSearch import HERE,C,read,store
from EighteenSixWitness import components
from SevenEcm import ECM,LIB
from sympy import isprime
import re


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--tag',required=True);ap.add_argument('--count',type=int,default=12);ap.add_argument('--timeout',type=int,default=10);ap.add_argument('--gp',action='store_true'); a=ap.parse_args()
    assert a.tag.isalnum() and a.timeout>0
    r=read(HERE/'SixUnsplitFinal72.json')['72']; items=components(r,a.count)
    def factor(row):
        z,e,d,n=row; cmd=['wsl','-d','Ubuntu','--','timeout',str(a.timeout)]
        if a.gp:
            cmd+=['/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M'];text=f'print(Vec(factor({n})[,1]));\n'
        else:
            cmd+=['env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c','65','50000'];text=f'{n}\n'
        try:
            p=run(cmd,input=text,text=True,capture_output=True,timeout=a.timeout+4);s=p.stdout;code=p.returncode
        except TimeoutExpired as ex:
            s=(ex.stdout or b'').decode();code='timeout'
        ds={int(t) for t in re.findall(r'\b\d+\b',s) if 1<int(t)<n and n%int(t)==0}
        keep=sorted({q for t in ds for q in (t,n//t) if isprime(q) and C.sigma(z,e)%q==0})
        print(z,e,d,n.bit_length(),code,keep,flush=True)
        return z,e,d,n.bit_length(),code,keep
    book={}
    with ThreadPoolExecutor(max_workers=3) as ex:
        out=list(ex.map(factor,items))
    for z,e,d,n,code,keep in out:
        if keep:
            k=f'{z},{e}';book[k]=sorted(set(book.get(k,()))|set(keep))
    store(HERE/f'SixLastUnsplit{a.tag}.json',{'results':out,'parameters':vars(a)});store(HERE/f'SixLastUnsplit{a.tag}Factors.json',book)

if __name__=='__main__':main()
