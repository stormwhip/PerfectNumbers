"""Screen exact nested compulsory axes under the bounded assisted f2:g1 split."""
import argparse
from pathlib import Path
import sys
from sympy import isprime

from TwoEulerScreen import HERE,R9,R6,R3,Z,exact,C,Trial,child_domain,derive,grow,read,store


def main(a):
    _,bans,ds,_=exact()
    axes=read(HERE/'TwoEulerAxes.json')
    source=read(HERE/'TwoEulerScreen.json')
    cfg=argparse.Namespace(tag='Unused',donors=False,no_bank=False,resume=False,preserve=True,
        edges=820,head=48,lookahead=4,witness_bits=2100,prime_bits=1600,bits=1200,limit=5000,witnesses=1100,rounds=85)
    cfg.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json',R6/'LowTwoFactors.json',R9/'AssistTwoFactors.json']
    t=Trial(cfg)
    for h in a.heights:
        ro=ds[h]; b,loc=derive(ro,bans); assert not loc['reason']
        q=axes[h]; assert isprime(q) and C.State(ro,absent=b[1:]).D%q==0
        key=f'{Z},{h}';t.factbook[key]=sorted(set(t.factbook.get(key,()))|{q})
        kids,tail=child_domain(ro,b,q)
        print('axis',h,q,len(kids),tail,flush=True)
        path=HERE/f'TwoEulerNestedH{h}.json'
        out=read(path) if path.exists() else {'pivot':q,'tail':tail,'domain':list(map(int,kids)),'cases':{}}
        assert (out['pivot'],out['tail'],out['domain'])==(q,tail,list(map(int,kids)))
        store(path,out)
        for k,rr in kids.items():
            old=out['cases'].get(k,{})
            if old.get('strict_hint'):continue
            bb,loc=derive(rr,b)
            if loc['reason']:continue
            val=grow(t,rr,bb,old.get('forest',source['cases'][h]['forest']),a.seconds)
            out['cases'][k]=val;store(path,out)
            print(h,k,val['floor'],val['strict_hint'],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('heights',nargs='+');p.add_argument('--seconds',type=float,default=4)
    main(p.parse_args())
