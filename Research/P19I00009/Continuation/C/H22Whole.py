"""Whole h22 binder: three exact exhaustive compulsory-prime axes."""
from argparse import ArgumentParser
from pathlib import Path
import json
import runpy
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H22 import P,Q,run as second_axis
from H22Third import R,run as third_axis


def verify():
    assert __debug__
    # Avoid the proof-tree module also called Verify.
    first=runpy.run_path(str(HERE/'Verify.py'))['verify']((22,))
    assert first['key']==[19,30] and first['closed_cells']==[] and len(first['fibers'])==1
    a,=first['fibers']
    b=second_axis()
    c=third_axis()
    assert a['scope']==[18,22] and a['owner']==str(P) and a['remaining']==[2]
    assert b['scope']==[18,22,P,2] and b['owner']==str(Q) and b['remaining']==[2]
    assert c['scope']==[18,22,P,2,Q,2] and c['owner']==str(R) and c['remaining']==[] and c['closed']
    for z in a,b,c:
        assert [r['scope'][-1] for r in z['cuts']]==z['axis']
        assert [r['scope'][-1] for r in z['cuts'] if not r['closed']]==z['remaining']
    out={'scope':[18,22],'closed':True,'axes':[], 'closed_cells':[[18,22]],'frontier_before':first['frontier_before']}
    for z in a,b,c:
        out['axes'].append({k:z[k] for k in ('scope','owner','axis','tail','remaining','cuts')})
    return out


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(verify()))
    if args.check:assert out==json.loads((HERE/'H22WholeReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
