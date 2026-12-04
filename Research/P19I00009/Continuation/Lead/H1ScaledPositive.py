"""Positive-three joint pricing with a scaled five coordinate."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1GenericVectors import price,run


def weighted(K):
    def call(P,fixed,bans,L,X,D,U,mins,gaps,J,A,ps,known):
        return price(P,fixed,bans,L,X,D,U,mins,gaps,J,A,ps,known,five_scale=K)
    return call


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('three',type=int); ap.add_argument('five',type=int,nargs='+')
    ap.add_argument('--cutoff',type=int,default=1801); ap.add_argument('--five-scale',type=int,required=True)
    ap.add_argument('--check',action='store_true'); a=ap.parse_args()
    out=run(a.cutoff,a.five,height=a.three,stronger=weighted(a.five_scale))
    if a.check:
        assert __debug__ and (a.three,a.five,a.cutoff,a.five_scale)==(36,[6],1801,125)
        assert out['scope']==[18,1,36] and out['tail']==1350 and len(out['axis'])==172
        assert [(r['v5'],r['closed'],r['lower_floor']) for r in out['results']]==[(6,True,2400)]
    print(json.dumps(dict(out,five_scale=a.five_scale),sort_keys=True,separators=(',',':')),flush=True)
