"""Bounded assisted forest discovery restricted to (7,24):f2:g18:h28."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R10=HERE.parent/'Round10'
sys.path.insert(0,str(R10))
from TwoEighteen import B,C,Trial,child_domain,config,data,derive,grow,read,score,store


def setup():
    rr,b,_,_=data()
    rr=child_domain(rr,b,58395133)[0]['28']; b,_=derive(rr,b)
    state=C.State(rr,absent=b[1:]); best=None; bestval=0
    for file in R10.glob('TwoEighteenSplit*.json'):
        record=read(file)
        if record['pivot']!=58395133 or '28' not in record['cases']:
            continue
        forest=record['cases']['28']['forest']; value=score(state,forest)[0]
        if value>bestval: best,bestval=forest,value
    assert best is not None
    return rr,b,best,bestval


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tag',required=True);p.add_argument('--axis',type=int)
    p.add_argument('--under',type=int,help='fixed previous 2551 height')
    p.add_argument('--pick',type=int,nargs='*');p.add_argument('--seconds',type=float,default=9)
    p.add_argument('--order',choices=('small','pressure'),default='small');p.add_argument('--prior',type=Path)
    a=p.parse_args();assert a.tag.isalnum()
    rr,b,best,bestval=setup()
    if a.under:
        rr=child_domain(rr,b,2551)[0][str(a.under)]; b,_=derive(rr,b)
        rec=read(HERE/'EighteenTwentyEightWeak.json')['cases'][str(a.under)]
        best=rec['forest']; bestval=score(C.State(rr,absent=b[1:]),best)[0]
    print('prior',len(str(bestval))-1,flush=True)
    cfg=config();cfg.factor_source+=sorted(HERE.glob('EighteenTwentyEight*Hints.json'));cfg.limit=12000
    t=Trial(cfg); orig=t.factbook.copy()
    ds,tail=child_domain(rr,b,a.axis) if a.axis else ({'0':rr},0)
    print('axis',a.axis,'domain',list(ds),'tail',tail,flush=True)
    out={'pivot':a.axis,'cases':{}}; tasks=[]; prior=read(a.prior)['cases'] if a.prior else {}
    for k,xx in ds.items():
        if a.pick and int(k) not in a.pick: continue
        bb,local=derive(xx,b)
        if local['reason']:
            out['cases'][k]={'arithmetic':local}; continue
        st=C.State(xx,absent=bb[1:]); seed=prior.get(k,{}).get('forest',best)
        rt,ed=t.seed(xx,st,seed,True)
        f={'roots':rt,'owners':ed,'head':64}; v=score(st,f)[0]
        tasks.append((v,k,xx,bb,f))
    dest=HERE/f'EighteenTwentyEight{a.tag}.json'
    if a.order=='pressure':tasks.sort(key=lambda z:-z[0])
    for v,k,xx,bb,f in tasks:
        result=grow(t,xx,bb,f,0 if v>B else a.seconds)
        out['cases'][k]=result; store(dest,out)
        print('h28',a.axis,k,{x:z for x,z in result.items() if x not in ('forest','floors')},flush=True)
    store(dest,out)
    hints={k:sorted(set(v)-set(orig.get(k,()))) for k,v in t.factbook.items() if set(v)-set(orig.get(k,()))}
    store(HERE/f'EighteenTwentyEight{a.tag}Hints.json',hints)


if __name__=='__main__':main()
