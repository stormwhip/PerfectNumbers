"""Bounded direct assisted forest work on four unsplit f18:g6 heights."""
import argparse
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
R10=HERE.parent/'Round10'; R9=HERE.parent/'Round9'
sys.path[:0]=[str(R10),str(R9)]
from EighteenSixScreen import C,child_domain,P,Q,Z,R3,R4,R5,Trial,read,store,eng

H=(2,46,60,72)

def scope(h):
    parent=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']
    return child_domain(parent,(19,),Z)[0][str(h)]


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',type=int,nargs='+',choices=H);p.add_argument('--tag',required=True);p.add_argument('--seconds',type=float,default=40);p.add_argument('--prior');args=p.parse_args()
    assert args.tag.isalnum() and (not args.prior or args.prior.isalnum())
    proof=read(R10/'EighteenSixBoundedReceipt.json')['proof']['cases']['6'];assert proof['missing']==list(H)
    candidates={}
    for f in sorted(R10.glob('EighteenSixScreen*.json')):
        for k,v in read(f).items():
            if k in map(str,H) and v.get('floor',0)>candidates.get(k,{}).get('floor',0):candidates[k]=v
    if args.prior:
        candidates.update(read(HERE/f'SixUnsplit{args.prior}.json'))
    books=sorted(R3.glob('SevenFactors*.json'))+sorted(R4.glob('CompulsoryFactors*.json'))+sorted(R5.glob('*Factors*.json'))+[R3/'SevenSharedFactors.json']+sorted(R9.glob('AssistEighteen*Factors.json'))+sorted(R10.glob('EighteenSix*Factors.json'))+sorted(HERE.glob('SixUnsplit*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag='SixUnsplit',factor_source=[b for b in books if b.exists()],rounds=95,witnesses=510,witness_bits=2400,seconds=args.seconds,head=64,edges=1800,limit=16000,bits=1600,prime_bits=1600)
    t=Trial(cfg);out={}
    for h in args.heights:
        r=scope(h); absent=tuple(sorted(eng.derive_absences(r))); assert len(absent)<=1
        eng.LowFourSearch.BAD=(19,)+absent;state=C.State
        def scoped(rows,**kwargs): return state(rows,absent=absent)
        C.State=scoped
        try: d=eng.LowFourSearch.grow(t,r,candidates[str(h)]['forest'])
        finally: C.State=state
        out[str(h)]={**d,'rows':r,'absent':list(absent)}
        store(HERE/f'SixUnsplit{args.tag}.json',out);store(HERE/f'SixUnsplit{args.tag}Factors.json',t.factbook)
        print(h,d['floor'],d['strict'],d['seconds'],flush=True)

if __name__=='__main__':main()
