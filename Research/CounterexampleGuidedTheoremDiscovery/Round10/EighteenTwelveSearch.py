"""Bounded g12 direct or nested forest growth, with certified local absence hints."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round9'))
from AssistEighteenSearch import C,Trial,child_domain,read,store,rows_at,derive_absences
import AssistEighteenSearch as engine


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('children',nargs='+');p.add_argument('--tag',required=True);p.add_argument('--seconds',type=float,default=15);p.add_argument('--prior');p.add_argument('--pivot',type=int);args=p.parse_args()
    assert args.tag.isalnum() and (not args.prior or args.prior.isalnum())
    rr=rows_at('12'); seeds=read(HERE.parent/'Round9/AssistEighteenHighRun.json'); baseline=seeds['12']['forest']
    children={'direct':rr}
    if args.pivot:
        z=args.pivot
        assert C.pc.prime64(z) and C.State(rr).D%z==0
        children,tail=child_domain(rr,(19,),z); print(z,'tail',tail,'domain',list(children),flush=True)
    r=HERE.parent
    books=sorted((r/'Round3').glob('SevenFactors*.json'))+sorted((r/'Round4').glob('CompulsoryFactors*.json'))+sorted((r/'Round5').glob('*Factors*.json'))+[r/'Round3/SevenSharedFactors.json']+sorted((r/'Round9').glob('AssistEighteen*Factors.json'))+sorted(HERE.glob('EighteenTwelve*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag='EighteenTwelve',factor_source=[b for b in books if b.exists()],
        rounds=85,witnesses=380,witness_bits=2300,seconds=args.seconds,head=64,edges=1750,limit=10000,bits=1550,prime_bits=1550)
    t=Trial(cfg); prior=read(HERE/f'EighteenTwelve{args.prior}.json') if args.prior else {}; out={}
    for h in args.children:
        rows=children[h]; absent=tuple(sorted(derive_absences(rows)))
        if len(absent)>1:
            out[h]={'arithmetic':True,'rows':rows,'absent':list(absent)};print(h,'arithmetic',flush=True)
        else:
            engine.LowFourSearch.BAD=(19,)+absent
            state=C.State
            def local_state(rows,**kwargs): return state(rows,absent=absent)
            C.State=local_state
            try:
                result=engine.LowFourSearch.grow(t,rows,prior.get(h,{}).get('forest',baseline))
            finally:
                C.State=state
            out[h]={**result,'rows':rows,'absent':list(absent)}
            print(h,absent,result['floor'],result['strict'],result['seconds'],flush=True)
        store(HERE/f'EighteenTwelve{args.tag}.json',out);store(HERE/f'EighteenTwelve{args.tag}Factors.json',t.factbook)

if __name__=='__main__': main()
