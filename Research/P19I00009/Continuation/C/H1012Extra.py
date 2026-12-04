"""Separate strict cuts on three exact primary heights left by H1012Small."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1012Small import P,DOM
from Axis import axis
from Multi import mixed
from Scope import scope

TARGETS={10:(8,),12:(14,16)}


def run():
    assert __debug__
    out=[]
    for h,es in TARGETS.items():
        p=P[h]; live,tail=axis(h,p)
        assert (live,tail)==DOM[h] and set(es)<=set(live)
        cuts=[]
        for e in es:
            m=mixed(h,scope(h)|{p:e})
            assert m['scope']==[18,h,p,e] and m['closed']
            cuts.append(m)
        out.append(dict(scope=[18,h],owner=str(p),exact_heights_excluded=list(es),cuts=cuts))
    return dict(fibers=out)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H1012ExtraReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
