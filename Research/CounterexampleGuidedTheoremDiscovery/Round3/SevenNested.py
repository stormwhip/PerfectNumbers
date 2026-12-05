"""Discovery only: reuse SevenSearch for one full nested exact exponent axis."""
import argparse
from pathlib import Path
import sys
from SevenSearch import C,HERE,Q,Trial,child_domain,read,store
from sympy import isprime


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trial',type=Path)
    p.add_argument('first',type=int)
    p.add_argument('second',type=int)
    p.add_argument('pivot',type=int)
    p.add_argument('--seconds',type=float,default=14)
    p.add_argument('--only',nargs='+',type=int)
    p.add_argument('--factor-source',type=Path,nargs='*',default=[])
    a=p.parse_args(); obj=read(a.trial)
    config=argparse.Namespace(**obj['config'])
    config.factor_source=a.factor_source; config.resume=True; config.preserve=True; config.seconds=a.seconds
    config.tag=f'N{a.first}V{a.second}P{a.pivot}'; trial=Trial(config)
    f,g,z=a.first,str(a.second),a.pivot
    rr=[(7,24),(Q,f)]; sp=obj['records'][str(f)]['split']; rr=child_domain(rr,(19,),sp['pivot'])[0][g]
    ss=C.State(rr); assert z not in ss.rows and z not in ss.bad and ss.D%z==0 and isprime(z)
    ds,tail=child_domain(rr,(19,),z)
    if a.only and not set(a.only)<=set(map(int,ds)):
        p.error(f'invalid exponent: domain {list(ds)}')
    path=HERE/f'SevenTrial{config.tag}.json'
    record=read(path) if path.exists() else {'rows':rr,'pivot':z,'tail':tail,'domain':list(map(int,ds)),'cases':{}}
    assert record['rows']==[list(r) for r in rr] or record['rows']==rr
    assert record['domain']==list(map(int,ds)) and record['tail']==tail
    print(f'full domain {record["domain"]}; strict bare tail at {tail}',flush=True)
    for v,child in ds.items():
        if a.only and int(v) not in a.only:
            continue
        prev=record['cases'].get(v,{})
        if prev.get('strict_hint'):
            continue
        rec=trial.search(child,prev.get('forest',sp['cases'][g]['forest']))
        record['cases'][v]=rec
        print(f,g,v,{k:r for k,r in rec.items() if k not in ('forest','floors')},flush=True)
        store(path,record); store(trial.factpath,trial.factbook)


if __name__=='__main__':
    main()
