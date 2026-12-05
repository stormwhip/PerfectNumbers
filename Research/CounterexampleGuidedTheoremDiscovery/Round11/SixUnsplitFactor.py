"""Bounded targeted factorization at f18:g6:h=46/60/72 mandatory outputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from subprocess import run,TimeoutExpired
from time import perf_counter
import sys
from sympy import isprime
from SixUnsplitSearch import C,Z,H,HERE,store
from SevenEcm import ECM,LIB

STRIP={46:1223,60:2441*1379089,72:293}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',nargs='+',type=int,choices=tuple(STRIP));p.add_argument('--tag',required=True);p.add_argument('--seconds',type=int,default=65);p.add_argument('--b1',type=int,default=60000);p.add_argument('--curves',type=int,default=300);p.add_argument('--gp',action='store_true'); a=p.parse_args();assert a.tag.isalnum() and a.seconds>0
    start=perf_counter()
    def factor(h):
        n=C.sigma(Z,h)//STRIP[h];assert n*STRIP[h]==C.sigma(Z,h)
        base=['wsl','-d','Ubuntu','--','timeout',str(a.seconds)]
        if a.gp:
            cmd=base+['/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']; text=f'print(Vec(factor({n})[,1]));\n'
        else:
            cmd=base+['env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c',str(a.curves),str(a.b1)];text=f'{n}\n'
        try:
            cp=run(cmd,input=text,text=True,capture_output=True,timeout=a.seconds+5); stdout=cp.stdout; status=cp.returncode
        except TimeoutExpired as e:
            stdout=(e.stdout or b'').decode();status='windows-timeout'
        import re
        ds=sorted({int(x) for x in re.findall(r'\b\d+\b',stdout) if 1<int(x)<n and n%int(x)==0})
        qs=sorted({q for d in ds for q in (d,n//d) if isprime(q)}); print(h,n.bit_length(),status,qs,round(perf_counter()-start,2),flush=True)
        return str(h),{'bits':n.bit_length(),'status':status,'proper_divisors':ds,'prime_hints':qs}
    with ThreadPoolExecutor(max_workers=3) as ex: out=dict(ex.map(factor,a.heights))
    store(HERE/f'SixUnsplit{a.tag}.json',{'parameters':vars(a),'results':out}); store(HERE/f'SixUnsplit{a.tag}Factors.json',{f'{Z},{h}':r['prime_hints'] for h,r in out.items()})

if __name__=='__main__':main()
