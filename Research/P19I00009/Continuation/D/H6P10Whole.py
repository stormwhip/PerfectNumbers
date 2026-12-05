"""Compose exact local P10 primary closure, without replaying historical h6."""
import argparse,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P10Narrow import X,Q,W,J,JAX,axis
from H6P10DeepNarrow import X as LOW,K,A,complete
from LowPacket import child


def check(name):return json.loads((HERE/(name+'Receipt.json')).read_bytes())


def combine(n,d,last):
    assert __debug__;qa=list(range(2,23,2));axis(n,X,Q,48,qa,[2]);assert not n['closed']
    j=n['downstream_q2'];axis(j,W,J,56,JAX,[2]);assert not j['closed'] and LOW==W+[J,2]
    k=complete(d,last)
    return dict(scope=X,owner=Q,strict_naked_tail=48,initial=qa,excluded=qa,remaining=[],closed=True,
                downstream_q2=dict(scope=W,owner=J,strict_naked_tail=56,initial=JAX,excluded=JAX,remaining=[],closed=True,downstream_j2=k),whole_second_cells_closed=[])


def run(receipts=False):
    names=('H6P10Narrow','H6P10DeepNarrow','H6P10K12');frozen=tuple(map(check,names))
    if receipts:return combine(*frozen)
    with ThreadPoolExecutor(max_workers=2) as ex:
        a=ex.submit(child,'H6P10Narrow.py');b=ex.submit(child,'H6P10DeepNarrow.py');c=ex.submit(child,'H6P10Daughter.py','2','12','--alt','--mode','scan')
        z=(a.result(),b.result(),c.result()['results'][0])
    assert z==frozen;return combine(*z)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--receipts',action='store_true');a=p.parse_args();z=run(a.receipts)
    assert z==check('H6P10Whole');print(json.dumps(z,sort_keys=True))
