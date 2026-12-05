"""Bounded assisted forest screening for the exact g10 pivot under the cold ban3."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from EighteenTen import BAD, PIVOT, NEW_OUTPUTS, old_scope
from AssistEighteenSearch import LowFourSearch, Trial, C, child_domain, read, store


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('heights',type=int,nargs='+');p.add_argument('--seconds',type=float,default=25)
    p.add_argument('--tag',required=True);p.add_argument('--prior',type=Path);a=p.parse_args()
    assert a.tag.isalnum()
    r3,r4,r5,r9=(HERE.parent/f'Round{i}' for i in (3,4,5,9))
    books=sorted(r3.glob('SevenFactors*.json'))+sorted(r4.glob('CompulsoryFactors*.json'))+sorted(r5.glob('*Factors*.json'))+[r3/'SevenSharedFactors.json']+sorted(r9.glob('AssistEighteen*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag=a.tag,factor_source=[x for x in books if x.exists()],
        bits=2200,prime_bits=1800,witness_bits=2700,rounds=110,witnesses=580,seconds=a.seconds,head=64,
        edges=1500,limit=24000)
    t=Trial(cfg)
    R=old_scope()['scope']; ds,_=child_domain(R,BAD,PIVOT)
    low=read(r9/'AssistEighteenLow.json')['10']['forest']
    prior=read(a.prior) if a.prior else {}
    out={}
    for h in a.heights:
        rr=ds[str(h)]; st=C.State(rr,absent=(3,))
        source=prior.get(str(h),{}).get('forest',low)
        alive={q for q in source['roots'] if q not in st.rows and q not in BAD and st.D%q==0}
        alive.update(q for q in NEW_OUTPUTS[h+1] if q not in st.rows and st.D%q==0)
        roots=sorted(alive); es=[]
        for q,z in source['owners']:
            if z in alive and q not in alive and q not in st.rows and q not in BAD:
                if st.D%q==0: roots.append(q)
                else: es.append([q,z])
                alive.add(q)
        seed={'roots':roots,'owners':es,'head':source['head']}
        rec=LowFourSearch.grow(t,rr,seed)
        out[str(h)]=rec
        store(HERE/f'EighteenTen{a.tag}.json',out)
        store(HERE/f'EighteenTen{a.tag}Factors.json',t.factbook)
        print(h,rec['floor'],rec['strict'],rec['seconds'],flush=True)


if __name__=='__main__':
    main()
