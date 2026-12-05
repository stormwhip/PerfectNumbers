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
        checks={36:(1350,{6:(True,2400)}),30:(1354,{6:(False,2361),10:(True,2403),12:(False,2399),
                16:(True,2448),22:(True,2461),30:(True,2477),40:(True,2526),42:(True,2535),
                46:(True,2555),48:(True,2567),52:(True,2584),58:(True,2614),60:(True,2625),
                72:(True,2682),76:(True,2704),78:(True,2712),82:(True,2731),90:(True,2772)})}
        assert __debug__ and a.three in checks
        if (a.cutoff,a.five_scale)==(1801,4096):
            assert a.three==30
            tail,expected=1354,{6:(False,2377),12:(True,2432)}
        else:
            assert (a.cutoff,a.five_scale)==(1801,125)
            tail,expected=checks[a.three]
        assert out['scope']==[18,1,a.three] and out['tail']==tail and len(out['axis'])==172 and a.five==list(expected)
        assert [(r['v5'],r['closed'],r['lower_floor']) for r in out['results']]==[(e,*s) for e,s in expected.items()]
    print(json.dumps(dict(out,five_scale=a.five_scale),sort_keys=True,separators=(',',':')),flush=True)
