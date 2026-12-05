"""Close f18/h6 only after the last exact primary-height 10 tree replays."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command
from Advance import whole


def run_bundles(workers):
    assert workers>=1
    a=command(HERE/'D/H6P10Whole.py',lines=True)[-1]
    assert a==json.loads((HERE/'D/H6P10WholeReceipt.json').read_bytes())
    return a


def apply(results,frontier,a):
    assert results['key']==frontier['key']==[19,30] and results['status']==frontier['status']=='OPEN'
    h=frontier['refined_cells']['18,6'];s=[18,6,int(h['owner']),10]
    assert h['open']==[10] and sorted(set(h['prior'])-set(h['closed']))==[10]
    assert a['scope']==s and a['whole_second_cells_closed']==[]
    b=a['downstream_q2'];c=b['downstream_j2']
    assert b['scope']==s+[a['owner'],2] and c['scope']==b['scope']+[b['owner'],2]
    for t,n,tail in ((a,11,48),(b,20,56),(c,20,84)):
        assert t['closed'] and not t['remaining'] and t['initial']==t['excluded'] and len(t['initial'])==n and t['strict_naked_tail']==tail
    whole(results,frontier,[18,6],'Continuation/D/H6P10Whole.py')
    return results,frontier
