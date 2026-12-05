"""Bind four additional x4 primary-sextic heights; no second original credit."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OnlySexticGeometryPacket import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);s=p['x4'];b=s['scope']+[s['sextic_owner']];live=s['sextic_remaining'];cut={}
    for e in (24,26,28,32):
        m='carrier' if e==28 else 'fast';z=read(f'X4SexticMid{e}{m.title()}Receipt.json','X4SexticMid.py',[str(e),'--mode',m],cold)
        assert e in live and z['scope']==b+[e] and z['closed'] and z['new_original_exclusions']==[]
        if e==24:assert z['reason']=='no local Euler placement';cut[str(e)]=z['reason'];continue
        h=z['geometry'];assert not any(h['interior_block']) and h['named_placement']==0 and h['ordinary_placement'][0]==0
        if e==28:assert z['carrier'] and all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in z['carrier'])
        else:assert not z['carrier'] and not any(h['ordinary_placement'])
        cut[str(e)]=dict(coordinates=h['coordinates'],classes=sum(c['classes'] for c in z['carrier']))
    remain=[e for e in live if str(e) not in cut];assert len(remain)==13
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],cold=cold,scope=s['scope'],sextic_owner=s['sextic_owner'],closed_heights=cut,sextic_remaining=remain,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticThirteenReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
