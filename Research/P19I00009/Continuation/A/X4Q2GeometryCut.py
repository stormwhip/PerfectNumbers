"""x4 Q2 strict role-zero geometry cuts under compulsory owner 331711."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Q2NestedCut import run as prior
from X4LowTwo import run as owner


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X4Q2NestedCutReceipt.json').read_bytes());s=b['scope'];q=331711;a=b['branches'][str(q)];k={28:19028,30:16195};z=json.loads((d/'X4LowTwo331711MiddleCrtReceipt.json').read_bytes());assert z['owner']==q and z['scope']==s and z['new_original_exclusions']==[] and set(a['remaining'])<=set(z['live']);assert z['remaining']==[h for h in z['live'] if h not in k]
    assert [r['height'] for r in z['results']]==list(k)
    for r in z['results']:
        h=r['height'];g=r['geometry'];assert h in a['remaining'] and r['closed'] and r['scope']==s+[q,h] and not r['carrier'] and g['coordinates']==k[h] and not (any(g['interior_block']) or any(g['ordinary_placement']) or g['named_placement'] or g['direct_products'])
    assert not cold or owner(q,list(k),True)==z
    rem=[h for h in a['remaining'] if h not in k];assert rem==[6,10,12,18,22,36,40,42]
    return dict(scope=s,owner=q,initial=a['remaining'],cut=list(k),remaining=rem,key=b['key'],budget_exponent=b['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2GeometryCutReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
