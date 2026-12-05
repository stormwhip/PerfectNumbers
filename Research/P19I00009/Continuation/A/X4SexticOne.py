"""Close the x4 Q25439 height 4 branch, with only height 2 remaining."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticTwo import run as prior
from X4LowFourSixOnly import run as four
from X4LowFourW import run as last,W


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X4SexticTwoReceipt.json').read_bytes());s=b['scope'];q=b['sextic_owner'];assert q==25439 and b['sextic_remaining']==[2,4];a=four(False);assert a==json.loads((d/'X4LowFourSixOnlyReceipt.json').read_bytes());assert a['scope']==s+[q,4,418810164654131521,2] and a['owner']==44605247386985317 and a['remaining']==[6]
    z=json.loads((d/'X4LowFourWReceipt.json').read_bytes());sc=a['scope']+[a['owner'],6];assert z['scope']==sc and z['owner']==W and z['closed'] and z['remaining']==[] and z['new_original_exclusions']==[] and z['live']==[1,2,16,18,22,28,30,33,36,37]
    assert [r['height'] for r in z['results']]==z['live'] and all(r['closed'] and r['scope']==sc+[W,r['height']] for r in z['results']);assert not cold or last()==z
    return dict(scope=s,sextic_owner=q,sextic_initial=[2,4],sextic_closed=[4],sextic_remaining=[2],key=b['key'],budget_exponent=b['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticOneReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
