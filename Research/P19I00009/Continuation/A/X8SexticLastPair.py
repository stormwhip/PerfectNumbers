"""Bind cold h4 and h8 exact shared-factor closures; only Q3389 h2 remains."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8SexticLastThree import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);scope=p['scope'];q=p['sextic_owner'];assert p['sextic_remaining']==[2,4,8]
    done={}
    for e in (4,8):
        z=read(f'X8SexticGeometry{e}CarrierReceipt.json','X8SexticGeometry.py',[str(e),'--carrier'],cold)
        assert z['scope']==scope+[q,e] and z['closed'] and not any(z['roles'][:3]) and z['carrier'] and z['new_original_exclusions']==[]
        assert all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in z['carrier'])
        done[str(e)]=sum(c['classes'] for c in z['carrier'])
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],scope=scope,sextic_owner=q,closure_classes=done,sextic_remaining=[2],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X8SexticLastPairReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
