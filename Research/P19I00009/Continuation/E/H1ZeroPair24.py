"""Independent exact no-three closure of v5=24 by disjoint sigma-support pairs."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroSupport import run as check_pairs


def run(check=False):
    parent=json.loads((HERE/'H1ZeroForcedFiveReceipt.json').read_bytes())
    state=parent['remaining']; assert parent['scope']==[18,1,0] and state==list(range(2,26,2))
    proof=json.loads((HERE/'H1ZeroSupportPairsReceipt.json').read_bytes())
    if check:assert proof==check_pairs((24,),pairs=True)
    assert proof['scope']==parent['scope'] and proof['scale']==1_048_576
    assert proof['diagnostic']==dict(complete=True,terms=2272,windows=2069)
    (row,)=proof['rows']; assert row==dict(v5=24,closed=True,floor=2405,charged=232,support_checks=1095)
    cut=[row['v5']]; remaining=sorted(set(state)-set(cut)); assert remaining==list(range(2,24,2))
    return dict(scope=proof['scope'],axis='v5',parent=state,closed=cut,remaining=remaining,ranked_lower_floor=row['floor'])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
