"""Bounded same-axis f18:g6 forest discovery using exact locally derived masks."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'Round9')]
import AssistEighteenSearch as eng
from EighteenSixReturn import P,Q,Z
from AssistEighteenSearch import R3,R4,R5,Trial,C,child_domain,read,store


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tag',required=True)
    ap.add_argument('--seconds',type=float,default=5)
    ap.add_argument('--shard',type=int,default=0)
    ap.add_argument('--shards',type=int,default=1)
    ap.add_argument('--only',nargs='*',type=int)
    ap.add_argument('--prior',nargs='*',default=[])
    ap.add_argument('--factor-files',nargs='*',type=Path,default=[])
    ap.add_argument('--fourth',type=int,nargs=2,metavar=('HEIGHT','PIVOT'))
    a=ap.parse_args(); assert a.tag.isalnum() and 0<=a.shard<a.shards and a.seconds>0
    arithmetic=read(HERE/'EighteenSixReturnReceipt.json')
    parent=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']
    children,tail=child_domain(parent,(19,),Z)
    assert list(map(int,children))==arithmetic['third_domain'] and tail==arithmetic['third_tail']
    if a.fourth:
        h,q=a.fourth; hh=str(h); assert hh in arithmetic['open']
        st=C.State(children[hh]); assert q not in st.rows and q not in st.bad and st.D%q==0
        from sympy import isprime
        assert isprime(q)
        sub,stail=child_domain(children[hh],(19,),q)
        choices={f'{hh}/{k}': rr for k,rr in sub.items()}
    else:
        choices={h:rr for h,rr in children.items() if h in arithmetic['open']}
    heights=[h for h in choices if a.only is None or int(h.rsplit('/',1)[-1]) in a.only][a.shard::a.shards]
    books=sorted(R3.glob('SevenFactors*.json'))+sorted(R4.glob('CompulsoryFactors*.json'))+sorted(R5.glob('*Factors*.json'))+[R3/'SevenSharedFactors.json']+sorted((HERE.parent/'Round9').glob('AssistEighteen*Factors.json'))+a.factor_files
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag='SixScreen',factor_source=books,
          rounds=100,witnesses=500,witness_bits=2400,seconds=a.seconds,head=64,edges=1700,limit=16000,bits=1600,prime_bits=1600)
    trial=Trial(cfg)
    baseline=read(HERE.parent/'Round9/AssistEighteenLow.json')['6']['forest']
    prior={}
    for tag in a.prior:
        assert tag.isalnum();prior.update(read(HERE/f'EighteenSixScreen{tag}.json'))
    out={}; path=HERE/f'EighteenSixScreen{a.tag}.json'; assert not path.exists()
    if a.fourth and not choices:
        store(path,{hh:{'strict':True,'empty_split':q,'rows':children[hh]}})
        print(hh,'strict empty exact split',q,stail,flush=True)
        return
    for h in heights:
        rows=choices[h]; old=prior.get(h,{})
        if old.get('strict'):continue
        base=prior.get(h.split('/')[0],{}).get('forest',baseline)
        # Preserve portability via AutoAbsence's certified 3/5 rule only.
        absent=tuple(sorted(eng.derive_absences(rows)))
        if len(absent)>1:
            print(h,'abundancy-conflict excluded from discovery',flush=True)
            continue
        eng.LowFourSearch.BAD=(19,)+absent; previous=C.State
        def scoped(rows,**kwargs): return previous(rows,absent=absent)
        C.State=scoped
        try:
            result=eng.LowFourSearch.grow(trial,rows,old.get('forest',base))
        finally:
            C.State=previous
        out[h]={**result,'rows':rows,'absent':list(absent), 'fourth_pivot':a.fourth[1] if a.fourth else None}
        store(path,out);store(HERE/f'EighteenSixScreen{a.tag}Factors.json',trial.factbook)
        print(h,result['floor'],result['strict'],result['seconds'],flush=True)


if __name__=='__main__': main()
