"""Cold scoped binder for 19→17→16→15→14 without rebuilding each census."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Zero19 import run as old
from H1Zero17 import run as a17
from H1Zero16 import run as a16, FLOORS as F16
from H1Zero15 import run as a15, FLOORS as F15
from H1Zero14 import run as a14
from H1ZeroScaledPrice import evaluate


def run(check=False):
    assert __debug__
    z19,z17,z16,z15,z14=(m() for m in (old,a17,a16,a15,a14))
    chain=(z17,z16,z15,z14)
    for a,b in zip((z19,*chain),chain):
        assert a['scope']==b['scope']==[18,1,0] and a['axis']==b['axis']=='v5'
        assert a['remaining']==b['parent']
        assert not set(b['remaining'])&set(b['closed']) and set(b['remaining'])|set(b['closed'])==set(b['parent'])
    if check:
        q17=evaluate(16384,z17['parent'])
        assert q17['scope']==[18,1,0] and q17['complete'] and q17['bases']==13 and q17['rebates']==10
        assert q17['diagnostic']==dict(complete=True,terms=2091,windows=2067)
        assert [r['v5'] for r in q17['rows'] if r['closed']]==z17['closed']
        assert [r['floor'] for r in q17['rows'] if r['v5'] in (34,36,38)]==[2399,2417,2435]
        q16=evaluate(16384,list(reversed(z16['parent'])),True)
        assert q16['scope']==[18,1,0] and q16['complete'] and q16['diagnostic']==q17['diagnostic']
        assert tuple(r['v5'] for r in q16['rows'])==tuple(reversed(z16['parent']))
        assert [r['v5'] for r in q16['rows'] if r['closed']]==z16['closed']
        assert tuple(r['floor'] for r in q16['rows'])==F16
        q15=evaluate(65536,list(reversed(z15['parent'])),True)
        assert q15['scope']==[18,1,0] and q15['complete'] and q15['bases']==20 and q15['rebates']==17
        assert q15['diagnostic']==dict(complete=True,terms=2117,windows=2068)
        assert tuple(r['v5'] for r in q15['rows'])==tuple(reversed(z15['parent']))
        assert [r['v5'] for r in q15['rows'] if r['closed']]==z15['closed']
        assert tuple(r['floor'] for r in q15['rows'])==F15
        q14=evaluate(1_048_576,(30,28,26),True)
        assert q14['scope']==[18,1,0] and q14['complete'] and q14['bases']==48 and q14['rebates']==45
        assert q14['diagnostic']==dict(complete=True,terms=2272,windows=2069)
        assert [(r['v5'],r['floor'],r['closed']) for r in q14['rows']]==[(30,2408,True),(28,2393,False),(26,2398,False)]
    gone=sorted(e for row in chain for e in row['closed'])
    assert len(gone)==len(set(gone))==5 and set(gone)|set(z14['remaining'])==set(z19['remaining'])
    return dict(scope=[18,1,0],axis='v5',parent=z19['remaining'],closed=gone,remaining=z14['remaining'])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
