"""Merge already cold-validated R-axis receipts; deliberately does not re-run their arithmetic."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2R2 import P,R,W


def run():
    assert __debug__;key=[18,6,P,2]
    a=json.loads((HERE/'H6P2NextReceipt.json').read_bytes())
    b=json.loads((HERE/'H6P2R2WholeReceipt.json').read_bytes())
    axis=list(range(2,25,2));x=[4,8,10,12,14,16,18,20,22,24]
    assert a==dict(key=[19,30],scope=key,owner=R,initial=axis,strict_naked_tail=51,excluded=x,remaining=[2,6],closed=False,whole_second_cells_closed=[])
    assert b==dict(key=[19,30],scope=key+[R,2],owner=W,initial=[2,4,6,8,10,12],strict_naked_tail=25,excluded=[2,4,6,8,10,12],remaining=[],closed=True,whole_second_cells_closed=[])
    return a|dict(excluded=[2,*x],remaining=[6],replayed_children=[2,4,8,10])

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P2ReceiptMergeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
