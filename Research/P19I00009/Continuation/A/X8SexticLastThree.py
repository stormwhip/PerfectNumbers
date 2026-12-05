"""Typed follow-on remaining to x8 sextic h2/h4/h8; no original credits."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OnlySexticGeometryPacket import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);x=p['x8'];base=x['scope']+[x['sextic_owner']];live=x['sextic_remaining'];assert live==[2,4,8,12,16,18,22,24,28,30]
    cut={}
    for e in live[3:]:
        carrier=e!=16;flags=['--carrier'] if carrier else [];suf='Carrier' if carrier else ''
        z=read(f'X8SexticGeometry{e}{suf}Receipt.json','X8SexticGeometry.py',[str(e),*flags],cold)
        assert z['scope']==base+[e] and z['closed'] and not any(z['roles'][:2]) and z['new_original_exclusions']==[]
        assert bool(z['carrier'])==carrier
        if e==12:assert z['fresh_linear']==dict(candidates=19,excluded=True) and z['roles'][2]==19
        else:assert z['roles'][2]==0
        assert all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in z['carrier'])
        cut[str(e)]=dict(classes=sum(c['classes'] for c in z['carrier']),coordinates=z['geometry_counts']['coordinates'])
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],cold=cold,scope=x['scope'],sextic_owner=x['sextic_owner'],sextic_remaining=live[:3],exclusions=cut,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X8SexticLastThreeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
