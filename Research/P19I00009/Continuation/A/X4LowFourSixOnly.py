"""The x4 Q4/U2 compulsory V has only height six left after the exact V10 carrier proof."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourTwo import run as prior
from X4LowFourSquare import V,run as square


def run(cold):
    d=Path(__file__).resolve().parent;p=prior(False);assert p==json.loads((d/'X4LowFourTwoReceipt.json').read_bytes());s=p['scope'];q=V[2];assert p['owner']==q and p['remaining']==[6,10]
    z=json.loads((d/'X4LowFourSquare2V10Receipt.json').read_bytes());assert z['scope']==s and z['owner']==q and z['live']==p['live'] and z['remaining']==[h for h in z['live'] if h!=10] and z['new_original_exclusions']==[]
    r,=z['results'];assert r['height']==10 and r['scope']==s+[q,10] and r['closed'];g=r['geometry'];assert g['coordinates']==37073 and g['ordinary_placement']==[0,0,0,2892397] and not(any(g['interior_block']) or g['named_placement'] or g['direct_products'])
    c,=r['carrier'];assert (c['index'],c['classes'],c['shapes'],c['coordinates'])==(7,17587231892,95199,14716) and not any(c[k] for k in ('divisions','divisors','guarded','oversize','lift_representatives','lift_zeros'))
    assert not cold or square(2,[10],True)==z
    return dict(scope=s,owner=q,initial=p['remaining'],cut=[10],remaining=[6],key=p['key'],budget_exponent=p['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4LowFourSixOnlyReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
