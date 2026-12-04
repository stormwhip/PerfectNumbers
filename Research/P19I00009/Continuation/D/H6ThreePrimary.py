"""Three additional exact h6 primary branches after the r18 typed baseline."""
import argparse,json,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2WholeR18 import P,run as old_run
from H6OtherNested import OWN,AX
from LowPacket import child


def combine(old,children):
    assert __debug__;x=[18,6];cuts=[1,4,8];initial=[1,4,8,10,12]
    assert old['scope']==x and old['owner']==P and not old['closed'] and old['remaining']==initial
    assert len(children)==len(cuts)
    for e,z in zip(cuts,children):
        t,v=AX[e];assert (z['scope'],z['owner'],z['strict_naked_tail'],z['initial'],z['excluded'],z['remaining'],z['closed'])==(x+[P,e],OWN[e],t,v,v,[],True)
    return dict(key=[19,30],scope=x,owner=P,strict_naked_tail=78,initial=initial,excluded=cuts,remaining=[10,12],closed=False,whole_second_cells_closed=[])


def run(receipts=False):
    old=old_run(True);old_expected=json.loads((HERE/'H6P2WholeR18Receipt.json').read_bytes());assert old==old_expected
    names=('H6P1Whole','H6P4Whole','H6P8Whole');frozen=[json.loads((HERE/(n+'Receipt.json')).read_bytes()) for n in names]
    if receipts:a=frozen
    else:
        with ThreadPoolExecutor(max_workers=2) as ex:a=[f.result() for f in [ex.submit(child,n+'.py') for n in names]]
        assert a==frozen
    return combine(old,a)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--receipts',action='store_true');a=p.parse_args();z=run(a.receipts)
    assert z==json.loads((HERE/'H6ThreePrimaryReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
