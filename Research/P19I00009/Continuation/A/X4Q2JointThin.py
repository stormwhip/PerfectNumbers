"""Project whole upper rows out of the exact simultaneous x4/Q2 grid."""
import argparse,json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Q2Joint import run as joint
from X4Q2UpperGeometryCut import run as upper
from X4Q2LowCut import run as low


def run(cold):
    d=Path(__file__).resolve().parent;a=upper(False);b=low(False);s=a['scope'];assert b['scope']==s and a==json.loads((d/'X4Q2UpperGeometryCutReceipt.json').read_bytes()) and b==json.loads((d/'X4Q2LowCutReceipt.json').read_bytes());assert [a['owner'],b['owner']]==[331711,418699]
    z=json.loads((d/'X4Q2JointReceipt.json').read_bytes());assert z['scope']==s and z['owners']==[a['owner'],b['owner']] and z['heights']==[a['initial'],b['remaining']] and z['new_original_exclusions']==[];assert not cold or joint(False)==z
    before=list(product(a['remaining'],b['remaining']));rows=[r for r in z['results'] if r['heights'][0] in a['remaining']];assert [tuple(r['heights']) for r in rows]==before and all(r['scope']==s+[a['owner'],r['heights'][0],b['owner'],r['heights'][1]] for r in rows)
    cut=[r['heights'] for r in rows if r['closed']];assert cut==[[10,32],[36,32],[36,38]]
    return dict(scope=s,owners=z['owners'],heights=[a['remaining'],b['remaining']],initial=len(before),cut=cut,remaining=[r['heights'] for r in rows if not r['closed']],key=a['key'],budget_exponent=a['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2JointThinReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
