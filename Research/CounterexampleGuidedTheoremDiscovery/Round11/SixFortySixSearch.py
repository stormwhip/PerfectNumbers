"""Bounded forest discovery only for f18:g6:h46."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R10=HERE.parent/'Round10'
sys.path.insert(0,str(R10))
from EighteenSixScreen import eng,Trial,C,child_domain,read,store,R3,R4,R5,P,Q,Z


def setup():
    g=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']
    rr=child_domain(g,(19,),Z)[0]['46']
    best=read(HERE.parent/'Round9/AssistEighteenLow.json')['6']['forest']; n=0
    for f in sorted(R10.glob('EighteenSixScreen*.json')):
        if f.stem.endswith('Factors'):continue
        book=read(f)
        rec=book.get('46',{})
        if type(rec) is dict and rec.get('forest') and rec['floor']>n:
            n=rec['floor'];best=rec['forest']
    return rr,best,n


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tag',required=True)
    p.add_argument('--seconds',type=float,default=8);p.add_argument('--axis',type=int,default=1223)
    p.add_argument('--shard',type=int,default=0);p.add_argument('--shards',type=int,default=1)
    p.add_argument('--pick',type=int,nargs='*');p.add_argument('--under',type=int)
    p.add_argument('--inner',type=int); p.add_argument('--retry',type=Path)
    a=p.parse_args();assert a.tag.isalnum()
    rr,base,floor=setup();print('prior',floor,flush=True)
    books=sorted(R3.glob('SevenFactors*.json'))+sorted(R4.glob('CompulsoryFactors*.json'))+sorted(R5.glob('*Factors*.json'))+[R3/'SevenSharedFactors.json']+sorted((HERE.parent/'Round9').glob('AssistEighteen*Factors.json'))+sorted(R10.glob('EighteenSix*Factors.json'))+sorted(HERE.glob('SixFortySix*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag='SixFortySix',factor_source=books,
      rounds=120,witnesses=1100,witness_bits=2600,seconds=a.seconds,head=64,edges=1700,limit=18000,bits=1700,prime_bits=1600)
    trial=Trial(cfg); prior={}
    for f in HERE.glob('SixFortySix*.json'):
        if f.stem.endswith(('Factors','Packet','Receipt')):continue
        v=read(f)
        if v.get('axis')==(1223 if a.under else a.axis) and v.get('under') is None:
            for h,r in v['cases'].items():
                if r.get('floor',0)>prior.get(h,{}).get('floor',0):prior[h]=r
    parent_bad=(19,)
    if a.under:
        rr=child_domain(rr,parent_bad,1223)[0][str(a.under)]
        parent_bad+=(tuple(sorted(eng.derive_absences(rr))))
        base=prior.get(str(a.under),{}).get('forest',base);prior={}
    if a.inner:
        assert a.under==4
        rr=child_domain(rr,parent_bad,8920462211)[0][str(a.inner)]
        parent_bad=(19,)+tuple(sorted(set(parent_bad[1:])|set(eng.derive_absences(rr))))
        base=read(HERE/'SixFortySixSub4Retry.json')['cases'][str(a.inner)]['forest']
    if a.retry:prior=read(a.retry)['cases']
    ds,t=child_domain(rr,parent_bad,a.axis)
    print('axis',a.axis,'under',a.under,'domain',list(ds),'tail',t,flush=True)
    out={'axis':a.axis,'under':a.under,'inner':a.inner,'cases':{}}; dest=HERE/f'SixFortySix{a.tag}.json'
    heights=[h for h in ds if a.pick is None or int(h) in a.pick][a.shard::a.shards]
    for h in heights:
        rows=ds[h]; old=prior.get(h,{})
        if old.get('strict'):continue
        absent=tuple(sorted(set(parent_bad[1:])|set(eng.derive_absences(rows))))
        if len(absent)>1:
            out['cases'][h]={'arithmetic':True};continue
        eng.LowFourSearch.BAD=(19,)+absent; previous=C.State
        def scoped(rows,**kwargs):return previous(rows,absent=absent)
        C.State=scoped
        try:res=eng.LowFourSearch.grow(trial,rows,old.get('forest',base))
        finally:C.State=previous
        out['cases'][h]=res
        store(dest,out);print(h,res['floor'],res['strict'],res['seconds'],flush=True)
    store(dest,out);store(HERE/f'SixFortySix{a.tag}Factors.json',trial.factbook)


if __name__=='__main__':main()
