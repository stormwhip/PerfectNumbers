"""Bind the strict forest packet to each compatible original x2 height."""
import argparse
import json
from pathlib import Path
import sys
from subprocess import check_output

HERE=Path(__file__).resolve().parent
H=HERE.parent
A=H/'Continuation/A'
sys.path[:0]=[str(A),str(HERE)]
import R6X2Extension as ext
T=ext.T

PIVOTS={2:865364749,4:7051889418745114050753927210739763425061,6:718109139587806068986390751613833703}
DIRECT=[8,16,22]


def check():
    assert __debug__
    ext.install()
    r,ax,_,_ = T.state()
    assert set(PIVOTS)|set(DIRECT) <= set(ax['open'])
    base=T.S+[T.P]
    expected={tuple(base+[e]) for e in DIRECT}
    splits=[]
    for e,q in PIVOTS.items():
        s = base+[e]
        w = {**r,T.P:e}
        z = T.exact_split(w,q,T.E.split(w,q))
        assert z['owner']==q and z['spectrum'] and z['first_unaffordable']>max(z['spectrum'])
        expected.update(tuple(s+[q,h]) for h in z['spectrum'])
        splits.append(dict(scope=s,split=z))
    certs=json.loads(check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/'X2Forest.py')]))
    realized={tuple(z['scope']) for z in certs if z['closed']}
    assert len(realized)==len(certs) and realized==expected, (expected-realized,realized-expected)
    return dict(scope=T.S,owner=T.P,heights=sorted([*DIRECT,*PIVOTS]),
                splits=splits,forest_proofs=certs,uncovered=sorted(set(ax['open'])-set(PIVOTS)-set(DIRECT)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
