"""Compose independently cold-checked exact terminal batches without overlap."""
from pathlib import Path
from functools import partial
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16DeepTerminal as D
from H20Whole import check

QB=((22,36,40,42,48),(12,16,18,20,26,10))
VB=((4,10,12,16,18,24),(6,22))


def run(v,*,receipts_only=False):
    assert __debug__ and v in (0,2)
    es=QB if v==0 else VB
    fn=D.fourth if v==0 else partial(D.fifth,2,high=True)
    nm='H16Child2Fourth2Terminal' if v==0 else 'H16Child2Fifth2High'
    k=None;st=[];cuts=[];owner=None
    for (i,a) in enumerate(es):
        f=f'{nm}Batch{"AB"[i]}Receipt.json'
        z=json.loads((HERE/f).read_bytes()) if receipts_only else fn(a)
        st.append(check(f,z));k=z['scope'] if k is None else k
        assert z['scope']==k and z['exact_heights_excluded']==list(a) and not z['closed']
        assert all(c['closed'] and c['scope'][:-2]==k for c in z['cuts'])
        assert [c['scope'][-1] for c in z['cuts']]==list(a)
        if v==2:
            assert z['owner']=='15733' and set(z['remaining'])==set(es[1-i]);owner=z['owner']
        else:assert all(c['scope'][-2]==1321 for c in z['cuts'])
        cuts.extend(z['cuts'])
    d=sorted(cuts,key=lambda c:c['scope'][-1]);e=[c['scope'][-1] for c in d]
    assert len(e)==len(set(e)) and set(e)==set(es[0])|set(es[1])
    if v==0:
        assert set(e)==D.Q_ES
        return dict(scope=k,stages=st,cuts=d,exact_heights_excluded=e,closed=False)
    return dict(scope=k,owner=owner,stages=st,cuts=d,exact_heights_excluded=e,remaining=[],closed=True)


if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser(description=__doc__);p.add_argument('v',type=int,choices=(0,2));p.add_argument('--bind-receipts',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.v,receipts_only=a.bind_receipts),indent=2))
