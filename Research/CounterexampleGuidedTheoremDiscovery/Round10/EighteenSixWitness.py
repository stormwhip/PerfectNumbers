"""Exact minimizing-witness ECM hints, scoped to unresolved 129641 children."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from math import gcd
from pathlib import Path
import sys
from subprocess import run,TimeoutExpired
from sympy import divisors,isprime

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round3'))
from SevenSearch import C,read,store
from SevenEcm import ECM,LIB


def components(rec,n):
    state=C.State([tuple(x) for x in rec['rows']],absent=tuple(rec['absent']))
    f=rec['forest']; ff=C.Forest(state,f['roots'],f['owners'],f['head'],record=True); _,mark=ff.lower(); seen=set(); out=[]
    for z,e,c in sorted(ff.witness(mark),key=lambda x:(-x[2].bit_length(),x[0])):
        if c<=1 or (z,e) in seen:continue
        seen.add((z,e)); parts={1:z-1}
        for d in divisors(e+1)[1:]:
            v=z**d-1
            for j,w in parts.items():
                if d%j==0:v//=w
            parts[d]=v; r=gcd(c,v)
            if 15<r.bit_length()<=1300 and not isprime(r):out.append((z,e,d,r))
            if len(out)>=n:return out
    return out


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('stages',nargs='+');p.add_argument('--tag',required=True)
    p.add_argument('--only',nargs='*');p.add_argument('--shard',type=int,default=0);p.add_argument('--shards',type=int,default=1)
    p.add_argument('--count',type=int,default=11);p.add_argument('--b1',type=int,default=12000);p.add_argument('--timeout',type=float,default=3)
    a=p.parse_args();assert a.tag.isalnum() and all(t.isalnum() for t in a.stages) and 0<=a.shard<a.shards
    memo={}
    for t in a.stages:
        for h,r in read(HERE/f'EighteenSixScreen{t}.json').items():
            if h not in memo or r['strict'] or not memo[h]['strict'] and r['floor']>memo[h]['floor']:memo[h]=r
    live=[h for h in sorted(memo,key=lambda v:tuple(map(int,v.split('/')))) if not memo[h]['strict'] and (a.only is None or h in a.only)][a.shard::a.shards]
    dest=HERE/f'EighteenSixWitness{a.tag}.json'; assert not dest.exists(); res={}; book={}; seen={}
    def probe(r):
        try:
            result=run(['wsl','-d','Ubuntu','--','timeout',str(a.timeout),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c','48',str(a.b1)],input=f'{r}\n',text=True,capture_output=True,timeout=a.timeout+2)
            nums={int(q) for q in result.stdout.split() if q.isdecimal()}
        except TimeoutExpired:nums=set()
        return sorted(q for q in nums if 2<q<r and r%q==0 and isprime(q))
    with ThreadPoolExecutor(max_workers=3) as pool:
        for h in live:
            r=components(memo[h],a.count); todo=set(n for _,_,_,n in r)-seen.keys()
            for n,v in zip(sorted(todo),pool.map(probe,sorted(todo))):seen[n]=v
            rows=[]
            for z,e,d,n in r:
                keep=[q for q in seen[n] if C.sigma(z,e)%q==0]; rows.append([z,e,d,n.bit_length(),keep])
                if keep:
                    key=f'{z},{e}';book[key]=sorted(set(book.get(key,()))|set(keep))
            res[h]={'witness_components':rows,'prior_floor':memo[h]['floor'],'B1':a.b1,'timeout':a.timeout,'curves':48}
            store(dest,res);store(HERE/f'EighteenSixWitness{a.tag}Factors.json',book)
            print(h,len(rows),sum(len(x[-1]) for x in rows),flush=True)


if __name__=='__main__': main()
