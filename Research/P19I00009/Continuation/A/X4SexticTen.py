"""Bind the exact h36/h40/h42 reductions after the x4 thirteen-height packet."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticThirteen import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);sc=p['scope'];u=p['sextic_owner'];live=p['sextic_remaining'];cut={}
    for e in (36,40,42):
        assert e in live
        if e==42:r=read('X4SexticMid42CarrierReceipt.json','X4SexticMid.py',['42','--mode','carrier'],cold)
        else:r=read(f'X4SexticUpperNew{e}Receipt.json','X4SexticUpperNew.py',[str(e)],cold)
        assert r['scope']==sc+[u,e] and r['closed'] and r['new_original_exclusions']==[]
        h=r['geometry'];assert not any(h['interior_block']) and not h['named_placement'] and not h['ordinary_placement'][0]
        if e==42:assert r['carrier'] and all(not(c['oversize'] or c['guarded'] or c['divisors']) for c in r['carrier'])
        else:assert not r['carrier'] and not any(h['ordinary_placement'])
        cut[str(e)]=dict(coordinates=h['coordinates'],classes=sum(c['classes'] for c in r['carrier']))
    rem=[e for e in live if str(e) not in cut];assert rem==[2,4,8,10,12,14,16,18,30,38]
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],scope=sc,sextic_owner=u,closed_heights=cut,sextic_remaining=rem,cold=cold,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticTenReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
