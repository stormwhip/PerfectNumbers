"""Bind whole exact x4/x8 sextic owner geometry exclusions, not originals."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OnlySexticRefinement import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);out={}
    for x,cut in ((4,[44,46]),(8,[38,40,42,46])):
        z=p[f'x{x}'];scope=z['scope'];q=z['sextic_owner'];live=z['sextic_remaining'];assert set(cut)<=set(live)
        for e in cut:
            carrier=x==8 and e in (40,46);args=[str(e)]+(['--carrier'] if carrier else [])
            prefix=f'X{x}SexticGeometry';suffix='Carrier' if carrier else '';d=read(f'{prefix}{e}{suffix}Receipt.json',f'{prefix}.py',args,cold)
            assert d['scope']==scope+[q,e] and d['closed']
            if x==4:assert d['surviving_roles']==[0,0,0,0]
            else:
                assert d['roles'][:3]==[0,0,0] and (bool(d['carrier'])==carrier)
                if not carrier:assert d['roles'][3]==0
                assert all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in d['carrier'])
        out[f'x{x}']=dict(scope=scope,sextic_owner=q,extra_closed=cut,sextic_remaining=[e for e in live if e not in cut])
    assert len(out['x4']['sextic_remaining'])==17 and len(out['x8']['sextic_remaining'])==10
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],cold=cold,new_original_exclusions=[],**out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('OnlySexticGeometryPacketReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
