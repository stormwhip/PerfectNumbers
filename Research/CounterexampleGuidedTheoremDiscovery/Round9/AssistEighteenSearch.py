"""Assist (7,24):18 by applying reconstructed local absence to exact forests."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R3,R4,R5,R6,R7=(HERE.parent/f'Round{i}' for i in (3,4,5,6,7))
sys.path[:0]=[str(R6),str(R7),str(R3)]
from LowFourSearch import Trial,C,child_domain,read,store
import LowFourSearch
from AutoAbsence import Q,derive_absences
from F18Scout import P,INNER

ROOT=[(7,24),(Q,18)]


def rows_at(tag):
    a=tag.split('/')
    ds,_=child_domain(ROOT,(19,),P)
    rows=ds[a[0]]
    if len(a)==2:
        assert a[0]=='4'
        sub,_=child_domain(rows,(19,),INNER)
        rows=sub[a[1]]
    return rows


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('path',nargs='+');ap.add_argument('--tag',required=True)
    ap.add_argument('--prior',nargs='*',default=[]);ap.add_argument('--seconds',type=float,default=35)
    ap.add_argument('--head',type=int,default=64)
    args=ap.parse_args(); assert args.tag.isalnum() and all(x.isalnum() for x in args.prior)
    books=sorted(R3.glob('SevenFactors*.json'))+sorted(R4.glob('CompulsoryFactors*.json'))+sorted(R5.glob('*Factors*.json'))+[R3/'SevenSharedFactors.json']+sorted(HERE.glob('AssistEighteen*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag=args.tag,factor_source=[p for p in books if p.exists()],
          rounds=100,witnesses=500,witness_bits=2400,seconds=args.seconds,head=args.head,edges=1700,limit=16000,bits=1600,prime_bits=1600)
    trial=Trial(cfg)
    prev=read(R5/'FocusedTrialRound4F18.json')['records']['18']['split']['cases']
    for tag in args.prior:
        prev.update(read(HERE/f'AssistEighteen{tag}.json'))
    out={}
    for key in args.path:
        candidates=rows_at(key); absent=tuple(sorted(derive_absences(candidates)))
        assert len(absent)<=1
        LowFourSearch.BAD=(19,)+absent
        # This is required by the old specialized search, whose only extra ban
        # here is 3. The unmasked implementation is shared via a state adapter.
        state_impl=C.State
        def local_state(rows,**kwargs):
            assert set(kwargs.get('absent',()))<={3}
            return state_impl(rows,absent=absent)
        C.State=local_state
        try:
            result=LowFourSearch.grow(trial,candidates,prev.get(key,prev[key.split('/')[0]]).get('forest'))
        finally:
            C.State=state_impl
        out[key]={**result,'rows':candidates,'absent':list(absent)}
        store(HERE/f'AssistEighteen{args.tag}.json',out)
        store(HERE/f'AssistEighteen{args.tag}Factors.json',trial.factbook)
        print(key,out[key]['absent'],result['floor'],result['strict'],result['seconds'],flush=True)

if __name__=='__main__': main()
