"""Independent exact no-three closure of v5=20 by targeted disjoint pairs."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroPair24 import run as parent
from H1ZeroSupport import run as prove


def run(check=False):
    inherited=parent()
    assert inherited==json.loads((HERE/'H1ZeroPair24Receipt.json').read_bytes())
    state=inherited['remaining']; assert inherited['scope']==[18,1,0] and state==list(range(2,24,2))
    proof=json.loads((HERE/'H1ZeroSupportPairs20TargetReceipt.json').read_bytes())
    if check:assert proof==json.loads(json.dumps(prove((20,),pairs=True,trace=True,target20=True)))
    assert proof['scope']==inherited['scope'] and proof['scale']==1_048_576
    assert proof['diagnostic']==dict(complete=True,terms=2272,windows=2069)
    (row,)=proof['rows']; assert {k:v for k,v in row.items() if k!='trace'}==dict(v5=20,closed=True,floor=2406,charged=224,support_checks=529)
    cut=[row['v5']]; remaining=sorted(set(state)-set(cut)); assert remaining==[2,4,6,8,10,12,14,16,18,22]
    return dict(scope=proof['scope'],axis='v5',parent=state,closed=cut,remaining=remaining,ranked_lower_floor=row['floor'])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
