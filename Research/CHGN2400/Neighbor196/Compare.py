"""Reproduce h198 reuse comparison and the h190 obstruction; no proofs here."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import HEIGHTS,Neighbors,need,replay


def main():
    sys.set_int_max_str_digits(0)
    for h,expected in zip(HEIGHTS,((34,22,383),(43,31,401))):
        stats=[]
        for reuse in (False,True):
            t=Neighbors(collect=True,reuse_198=reuse)
            out=replay(h,t,pinned=reuse)
            width=max((b-a+1).bit_length() for _,_,_,a,b in t.gaps)
            stats.append((out['fresh'],width))
        need(stats==[(expected[0],expected[2]),(expected[1],expected[2])],'unexpected reuse comparison')
        print(f'h{h}: fresh gaps {stats[0][0]} -> {stats[1][0]}; widest {expected[2]} bits',flush=True)
    try:
        replay(190,Neighbors(collect=True),pinned=False)
    except ValueError as e:
        text=str(e); m=23**110
        prefix=f'unresolved exterior Euler window: depth=110, count=7, first={2*m-1}, cap='
        need(text.startswith(prefix),'unexpected lower-height obstruction')
        cap=int(text[len(prefix):]);need(26*m-1<=cap<30*m-1,'unexpected exterior cap')
        print('h190 obstructed: depth 110; (2+4i)*23**110-1 for i=0..6 in first exterior window; not proved')
    else:raise ValueError('missing expected h190 obstruction')


if __name__=='__main__':main()
