"""Assisted f2:g1: focus exact fourth residuals and minimizing witness factors."""
import argparse
from pathlib import Path
from subprocess import run,TimeoutExpired
import sys

HERE=Path(__file__).resolve().parent
R10=HERE.parent/'Round10'
sys.path.insert(0,str(R10))
from TwoEulerScreen import C,R3,R6,R9,Trial,derive,exact,child_domain,grow,read,store
from AssistTwo import score
from sympy import isprime

CASES={(2,16),(2,18),(6,4),(6,6),(10,4)}
ECM='/home/storm/opt/p19-tools/usr'


def setup(h,k):
    _,bans,ds,_=exact(); rows=ds[str(h)]; bans,_=derive(rows,bans)
    d=read(R10/f'TwoEulerNestedH{h}.json'); q=d['pivot']
    ks,t=child_domain(rows,bans,q); assert t==d['tail'] and list(map(int,ks))==d['domain']
    rows=ks[str(k)]; bans,local=derive(rows,bans); assert not local['reason']
    return rows,bans,d['cases'][str(k)]['forest']


def build():
    a=argparse.Namespace(tag='Unused',donors=False,no_bank=False,resume=False,preserve=True,
        edges=1200,head=80,lookahead=5,witness_bits=2300,prime_bits=1600,bits=1200,limit=6500,witnesses=1400,rounds=110)
    a.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json',R6/'LowTwoFactors.json',R9/'AssistTwoFactors.json']
    a.factor_source+=sorted(HERE.glob('EulerNarrowH*Factors.json'))
    a.factor_source+=sorted(HERE.glob('EulerLastTwoWitness.json'))
    return Trial(a)


def factor(t,p,e,c,seconds,b1):
    key=f'{p},{e}'; seed=set(t.factbook.get(key,()))
    for q in {2,*seed}:
        while c%q==0:c//=q
    if c<=1:return set()
    if isprime(c):return {int(c)}
    try:
        cp=run(['wsl','-d','Ubuntu','--','timeout',str(seconds),'env',f'LD_LIBRARY_PATH={ECM}/lib/x86_64-linux-gnu',f'{ECM}/bin/ecm','-q','-c','110',str(b1)],input=f'{c}\n',text=True,capture_output=True,timeout=seconds+15)
    except TimeoutExpired:
        return set()
    new={int(s) for s in cp.stdout.split() if s.isdecimal() and 2<int(s)<c and c%int(s)==0 and isprime(int(s))}
    rem=c
    for q in new:
        while rem%q==0:rem//=q
    if 1<rem<c and isprime(rem):new.add(int(rem))
    print(p,e,c.bit_length(),sorted(new),flush=True)
    return new


def explore(a):
    h,k=a.h,a.k; assert (h,k) in CASES
    rows,bans,prior=setup(h,k); t=build()
    stem=f'EulerNarrowH{h}K{k}'; out=HERE/(stem+'Direct.json'); fp=HERE/(stem+'Factors.json')
    if out.exists():prior=read(out)['forest']
    effects=read(fp) if fp.exists() else {}
    st=C.State(rows,absent=bans[1:])
    _, ff, mark=score(st,prior,True)
    exact_out=C.sigma(*rows[-1]); witnesses=sorted((v for v in ff.witness(mark) if v[2]>1),key=lambda v:-v[2])
    for p,e,c in [(*rows[-1],exact_out),*witnesses[:a.witnesses]]:
        hits=factor(t,p,e,c,a.ecm,a.b1)
        if hits:
            key=f'{p},{e}'; effects[key]=sorted(set(effects.get(key,()))|hits)
            t.factbook[key]=sorted(set(t.factbook.get(key,()))|hits);store(fp,effects)
    v=grow(t,rows,bans,prior,a.seconds);store(out,v)
    print(h,k,v['floor'],v['strict_hint'],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('h',type=int);p.add_argument('k',type=int)
    p.add_argument('--seconds',type=float,default=27);p.add_argument('--ecm',type=int,default=14)
    p.add_argument('--b1',type=int,default=95000);p.add_argument('--witnesses',type=int,default=4)
    p.add_argument('--split',type=int)
    p.add_argument('--fifth',type=int,nargs='*')
    a=p.parse_args()
    if a.split:
        rows,bans,prior=setup(a.h,a.k); q=a.split
        assert isprime(q) and C.State(rows,absent=bans[1:]).D%q==0
        ds,tail=child_domain(rows,bans,q); stem=f'EulerNarrowH{a.h}K{a.k}'
        f=HERE/(stem+'Split.json'); direct=HERE/(stem+'Direct.json')
        if direct.exists():prior=read(direct)['forest']
        r=read(f) if f.exists() else {'pivot':q,'domain':list(map(int,ds)),'tail':tail,'cases':{}}
        assert (r['pivot'],r['domain'],r['tail'])==(q,list(map(int,ds)),tail)
        t=build(); t.factbook.setdefault(f'{rows[-1][0]},{rows[-1][1]}',[])
        for j,kid in ds.items():
            if a.fifth and int(j) not in a.fifth:continue
            b,local=derive(kid,bans); old=r['cases'].get(j,{})
            if local['reason'] or old.get('strict_hint'):continue
            base=old.get('forest',prior)
            if old and a.witnesses:
                _,ff,mark=score(C.State(kid,absent=b[1:]),base,True)
                ws=sorted((x for x in ff.witness(mark) if x[2]>1),key=lambda x:-x[2])
                for u,e,c in [(*kid[-1],C.sigma(*kid[-1])),*ws[:a.witnesses]]:
                    hits=factor(t,u,e,c,a.ecm,a.b1)
                    if hits:
                        key=f'{u},{e}'; t.factbook[key]=sorted(set(t.factbook.get(key,()))|hits)
            v=grow(t,kid,b,base,a.seconds); r['cases'][j]=v;store(f,r)
            print(a.h,a.k,j,v['floor'],v['strict_hint'],flush=True)
    else:
        explore(a)
