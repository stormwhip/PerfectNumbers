"""Grow the fourteen exact g16 children at the newly certified mandatory pivot."""
import argparse
import sys
from AssistEighteenSearch import HERE,R3,R4,R5,Trial,C,child_domain,read,store,rows_at,derive_absences
import AssistEighteenSearch as engine

Z=41142795091891


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('children',nargs='+');p.add_argument('--tag',required=True);p.add_argument('--seconds',type=float,default=10);p.add_argument('--prior');args=p.parse_args()
    assert args.tag.isalnum() and (not args.prior or args.prior.isalnum())
    rr=rows_at('16'); assert C.pc.prime64(Z) and C.sigma(rr[-1][0],16)%Z==0
    children,tail=child_domain(rr,(19,),Z); assert tail==65
    books=sorted(R3.glob('SevenFactors*.json'))+sorted(R4.glob('CompulsoryFactors*.json'))+sorted(R5.glob('*Factors*.json'))+[R3/'SevenSharedFactors.json']+sorted(HERE.glob('AssistEighteen*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag='HighSplit',factor_source=[p for p in books if p.exists()],
        rounds=80,witnesses=360,witness_bits=2200,seconds=args.seconds,head=64,edges=1900,limit=12000,bits=1600,prime_bits=1600)
    t=Trial(cfg); baseline=read(HERE/'AssistEighteenHighRun.json')['16']['forest']
    prior=read(HERE/f'AssistEighteenHigh{args.prior}.json') if args.prior else {}; out={}
    for h in args.children:
        rows=children[h]; absent=tuple(sorted(derive_absences(rows)))
        if len(absent)>1:
            out[h]={'arithmetic':True,'rows':rows,'absent':list(absent)};print(h,out[h],flush=True)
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
        store(HERE/f'AssistEighteenHigh{args.tag}.json',out);store(HERE/f'AssistEighteenHigh{args.tag}Factors.json',t.factbook)

if __name__=='__main__': main()
