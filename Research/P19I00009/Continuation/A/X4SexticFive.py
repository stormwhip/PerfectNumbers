"""Bind the exact low h10/h16/h18 closures and retain five x4 heights."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticEight import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);s=p['scope'];Q=p['sextic_owner'];live=p['sextic_remaining'];cuts={}
    for e,h in ((10,[6,10,12]),(16,[4,6]),(18,[2,4,6,8,10,12])):
        suffix='Strong' if e==18 else '';z=read(f'X4LowOwner{e}{suffix}Receipt.json','X4LowOwner.py',[str(e)],cold)
        assert e in live and z['scope']==s+[Q,e] and z['closed'] and z['remaining']==[] and z['live']==h
        assert [r['height'] for r in z['results']]==h and all(r['closed'] and r['scope']==z['scope']+[z['owner'],r['height']] for r in z['results'])
        cuts[str(e)]=dict(owner=z['owner'],live=h)
    rem=[e for e in live if str(e) not in cuts];assert rem==[2,4,8,12,14]
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],cold=cold,scope=s,sextic_owner=Q,sextic_remaining=rem,closed_heights=cuts,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticFiveReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
