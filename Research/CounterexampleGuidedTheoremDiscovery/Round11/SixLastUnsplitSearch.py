"""Bounded h2 split or h72 direct witness-assisted search; scoped outputs."""
import argparse
from pathlib import Path
import sys
from SixUnsplitSearch import HERE,R10,R9,R3,R4,R5,C,Trial,scope,child_domain,read,store,eng
from SixUnsplitLocal import replay as local

Z2=84456877


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('2','72'));p.add_argument('--tag',required=True);p.add_argument('--seconds',type=float,default=8);p.add_argument('--prior',nargs='*',default=[]);p.add_argument('--only',type=int,nargs='+');p.add_argument('--shard',type=int,default=0);p.add_argument('--shards',type=int,default=1);a=p.parse_args()
    assert a.tag.isalnum() and all(x.isalnum() for x in a.prior) and 0<=a.shard<a.shards
    parent=scope(a.mode); base=read(HERE/('SixUnsplitFinal72.json' if a.mode=='72' else 'SixUnsplitBaseline.json'))[a.mode]['forest']; prev={}
    for tag in a.prior:prev.update(read(HERE/f'SixLastUnsplit{tag}.json'))
    if a.mode=='2':
        child,_=child_domain(parent,(19,),Z2); arithmetic=local()['fourth'][2]['closed']; child={k:r for k,r in child.items() if k not in arithmetic and (a.only is None or int(k) in a.only)}
    else: child={'72':parent}
    books=sorted(R3.glob('SevenFactors*.json'))+sorted(R4.glob('CompulsoryFactors*.json'))+sorted(R5.glob('*Factors*.json'))+[R3/'SevenSharedFactors.json']+sorted(R9.glob('AssistEighteen*Factors.json'))+sorted(R10.glob('EighteenSix*Factors.json'))+sorted(HERE.glob('SixUnsplit*Factors.json'))+sorted(HERE.glob('SixLastUnsplit*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag='SixLastUnsplit',factor_source=[b for b in books if b.exists()],rounds=85,witnesses=360,witness_bits=2350,seconds=a.seconds,head=64,edges=1900,limit=14000,bits=1600,prime_bits=1600)
    trial=Trial(cfg);out={}
    for k,r in list(child.items())[a.shard::a.shards]:
        absent=tuple(sorted(eng.derive_absences(r)));assert len(absent)<=1
        eng.LowFourSearch.BAD=(19,)+absent;state=C.State
        def scoped(rows,**kw):return state(rows,absent=absent)
        C.State=scoped
        try: result=eng.LowFourSearch.grow(trial,r,prev.get(k,{}).get('forest',base))
        finally:C.State=state
        out[k]={**result,'rows':r,'absent':list(absent)}
        store(HERE/f'SixLastUnsplit{a.tag}.json',out);store(HERE/f'SixLastUnsplit{a.tag}Factors.json',trial.factbook)
        print(k,result['floor'],result['strict'],result['seconds'],flush=True)

if __name__=='__main__':main()
