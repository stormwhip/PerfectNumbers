"""The anchor-2 x30 forced owner 54251 now has only height 2 alive."""
import json,sys,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LowerTwo import run as parent
from X30LastAxis import run as axis,V
from X30EightTwo import run as middle,W,K
from X30EightTwoEnd import run as end

def run(cold):
    d=Path(__file__).resolve().parent;p=parent(False);assert p==json.loads((d/'X30LowerTwoReceipt.json').read_bytes()) and p['remaining']==[2,8];s=p['scope']+[p['owner'],8]
    for f,fn,sc,q,rem in (('X30LastAxis8CrtReceipt.json',lambda:axis(8,[],True),s,V[8],[2]),('X30EightTwoReceipt.json',lambda:middle([],False),s+[V[8],2],W,[2]),('X30EightTwoEndReceipt.json',end,s+[V[8],2,W,2],K,[])):
        z=json.loads((d/f).read_bytes());assert z['scope']==sc and z['owner']==q and z['remaining']==rem and z['new_original_exclusions']==[]
        assert [r['height'] for r in z['results']]==z['live'] and [r['height'] for r in z['results'] if not r['closed']]==rem and all(r['scope']==sc+[q,r['height']] for r in z['results']);assert not cold or fn()==z
    return dict(scope=p['scope'],owner=p['owner'],initial=p['remaining'],cut=[8],remaining=[2],new_original_exclusions=[],key=p['key'],budget_exponent=p['budget_exponent'],cold=cold)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30LowerOneReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
