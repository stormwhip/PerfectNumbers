"""Discovery-only bounded ECM on residuals supporting the actual minimizing witness."""
import argparse
from math import gcd
from pathlib import Path
from subprocess import run, TimeoutExpired
import sys
from time import perf_counter
from sympy import divisors,isprime
from SevenSearch import C,HERE,Q,read,store,child_domain

ECM='/home/storm/opt/p19-tools/usr/bin/ecm'
LIB='/home/storm/opt/p19-tools/usr/lib/x86_64-linux-gnu'


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trial',type=Path)
    p.add_argument('first',type=int)
    p.add_argument('--second',type=int)
    p.add_argument('--count',type=int,default=10)
    p.add_argument('--seconds',type=float,default=8)
    p.add_argument('--b1',type=int,default=4000)
    p.add_argument('--curves',type=int,default=24)
    a=p.parse_args(); obj=read(a.trial)['records'][str(a.first)]
    rows=[(7,24),(Q,a.first)]
    if a.second is None:
        rec=obj['direct']
    else:
        split=obj['split']; k=str(a.second)
        rows=child_domain(rows,(19,),split['pivot'])[0][k]; rec=split['cases'][k]
    f=rec['forest']; ff=C.Forest(C.State(rows),f['roots'],f['owners'],f['head'],record=True)
    v,mark=ff.lower(); tick=perf_counter()
    work=sorted(ff.witness(mark),key=lambda x:(-x[2],x[0]))
    seen=set(); found={}; attempted=0
    for z,e,c in work:
        if c<=1 or (z,e) in seen:
            continue
        seen.add((z,e)); parts={1:z-1}
        for d in divisors(e+1)[1:]:
            n=z**d-1
            for h,m in parts.items():
                if d%h==0:
                    n//=m
            parts[d]=n
            r=gcd(n,c)
            if r<=1 or isprime(r):
                continue
            attempted+=1
            try:
                # The Linux timeout also bounds orphaned ECM work if Windows
                # waits on WSL process shutdown. -q prints the discovered factors.
                cp=run(['wsl','-d','Ubuntu','--','timeout',str(a.seconds),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c',str(a.curves),str(a.b1)],input=f'{r}\n',text=True,capture_output=True,timeout=a.seconds+3)
                candidates={int(t) for t in cp.stdout.split() if t.isdecimal()}
            except TimeoutExpired:
                candidates=set()
            keep={q for q in candidates if 2<q<r and r%q==0 and C.sigma(z,e)%q==0 and isprime(q)}
            if keep:
                found.setdefault(f'{z},{e}',set()).update(keep)
            print(a.first,a.second,z,e,d,r.bit_length(),sorted(keep),round(perf_counter()-tick,3),flush=True)
            if attempted>=a.count:
                break
        if attempted>=a.count:
            break
    store(HERE/f'SevenECM{a.first}V{a.second}.json',{k:sorted(v) for k,v in found.items()})
    print(f'discovery only: {attempted} residual components, {sum(map(len,found.values()))} prime hints; starting floor {len(str(v))-1}',flush=True)


if __name__=='__main__':
    main()
