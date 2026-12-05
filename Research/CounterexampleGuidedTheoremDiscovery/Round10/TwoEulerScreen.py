"""Assisted f2:g1: exact compulsory axis, ranked bounded forest screen."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R9=HERE.parent/'Round9'
sys.path.insert(0,str(R9))
from AssistTwo import C,R3,R6,TRIAL,Trial,child_domain,derive,grow,inventory,read,store

Z=18041773231
FACTORS=(17,47,263,563514557,Z,229,2551,2801)


def exact():
    _,ds,_=inventory()
    rows=ds['1']
    p,e=rows[-1]
    assert (p,e)==(4272842480606632570224757,1)
    assert C.sigma(p,1)==2*17*47*263*563514557*Z
    bans,local=derive(rows)
    assert not local['reason'] and bans==(19,)
    st=C.State(rows)
    assert st.fixed_euler and all(C.pc.prime64(q) and st.D%q==0 for q in FACTORS)
    ds,tail=child_domain(rows,bans,Z)
    assert len(ds)==56 and tail==225
    return rows,bans,ds,tail


def run(a):
    rows,bans,ds,tail=exact()
    prior=read(TRIAL)['direct']['1']['forest']
    cfg=argparse.Namespace(tag='Unused',donors=False,no_bank=False,resume=False,preserve=True,
        edges=660,head=40,lookahead=3,witness_bits=1900,prime_bits=1450,bits=1100,limit=4200,witnesses=950,rounds=70)
    cfg.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json',R6/'LowTwoFactors.json',R9/'AssistTwoFactors.json']
    t=Trial(cfg)
    for k,v in zip((rows[-1],rows[-2],rows[0]),(FACTORS[:5],(229,rows[-1][0]),(2551,2801,rows[1][0]))):
        s=f'{k[0]},{k[1]}'
        t.factbook[s]=sorted(set(t.factbook.get(s,()))|set(v))
    path=HERE/'TwoEulerScreen.json'
    report=read(path) if path.exists() else {'pivot':Z,'domain':list(map(int,ds)),'tail':tail,'cases':{}}
    assert report['pivot']==Z and report['domain']==list(map(int,ds)) and report['tail']==tail
    selection=list(ds) if a.order=='asc' else list(reversed(ds))
    for h in selection:
        if a.only and int(h) not in a.only:continue
        old=report['cases'].get(h,{})
        if old.get('strict_hint'):continue
        branch=ds[h]; b,loc=derive(branch,bans)
        if loc['reason']:
            print(h,'arithmetic',loc,flush=True)
            continue
        v=grow(t,branch,b,old.get('forest',prior),a.seconds)
        report['cases'][h]=v;store(path,report)
        print(h,v['floor'],v['strict_hint'],v['seconds'],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seconds',type=float,default=3)
    p.add_argument('--order',choices=('asc','desc'),default='desc')
    p.add_argument('--only',nargs='+',type=int)
    run(p.parse_args())
