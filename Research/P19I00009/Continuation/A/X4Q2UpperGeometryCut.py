"""Exclude compulsory-owner 331711 heights 40 and 42 by separate native geometry scans."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Q2MiddleCut import run as prior
from X4LowTwo import run as owner


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X4Q2MiddleCutReceipt.json').read_bytes());s=b['scope'];q=331711;a=b['branches'][str(q)]['remaining'];cut=[40,42]
    z=json.loads((d/'X4LowTwo331711H40H42Receipt.json').read_bytes());assert z['scope']==s and z['owner']==q and z['new_original_exclusions']==[] and set(a)<=set(z['live']) and z['remaining']==[h for h in z['live'] if h not in cut]
    assert [r['height'] for r in z['results']]==cut
    for r,n,o in zip(z['results'],(36794,35196),(804548,0)):
        h=r['height'];g=r['geometry'];assert h in a and r['closed'] and r['scope']==s+[q,h] and g['coordinates']==n and g['ordinary_placement']==[0,0,0,o] and not(any(g['interior_block']) or g['named_placement'] or g['direct_products'])
        if not o:assert not r['carrier']
        else:
            c,=r['carrier'];assert (c['index'],c['classes'],c['coordinates'],c['shapes'])==(7,116943300,5907,46405) and not any(c[k] for k in ('divisions','divisors','guarded','oversize','lift_zeros','lift_representatives'))
    assert not cold or owner(q,cut,True)==z
    rem=[h for h in a if h not in cut];assert rem==[6,10,12,36]
    return dict(scope=s,owner=q,initial=a,cut=cut,remaining=rem,key=b['key'],budget_exponent=b['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2UpperGeometryCutReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
