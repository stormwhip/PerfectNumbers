"""Strict x4 Q4/U2 V census: only V6 and V10 remain."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourOnly import run as prior
from X4LowFourSquare import run as square,U,V
from X4LowFourTwoEuler import run as euler,W as E
from X4LowFourTwoLast import run as last,W


def run(cold):
    d=Path(__file__).resolve().parent;p=prior(False);assert p==json.loads((d/'X4LowFourOnlyReceipt.json').read_bytes()) and p['owner']==U and p['remaining']==[2];s=p['scope']+[U,2];v=V[2]
    def bind(z,sc,q):
        assert z['scope']==sc and z['owner']==q and z['new_original_exclusions']==[];r=z['results'];assert len({w['height'] for w in r})==len(r) and all(w['height'] in z['live'] and w['scope']==sc+[q,w['height']] for w in r)
        good={w['height'] for w in r if w['closed']};assert z['remaining']==sorted(set(z['live'])-good);return good
    b=json.loads((d/'X4LowFourSquare2PriceReceipt.json').read_bytes());g=bind(b,s,v);assert [z['height'] for z in b['results']]==b['live'] and b['remaining']==[1,4,6,10,12]
    if cold:
        # V10/12 subsequently received extra proved hints; replay all old strict exclusions, not stale open diagnostics.
        r=square(2,sorted(g),False);assert r['live']==b['live'] and r['results']==[x for x in b['results'] if x['closed']] and bind(r,s,v)==g
    for h,q,fn,f in ((1,E,'X4LowFourTwoEulerReceipt.json',lambda:euler([])),(4,W,'X4LowFourTwoLastReceipt.json',last)):
        z=json.loads((d/fn).read_bytes());assert bind(z,s+[v,h],q)==set(z['live']) and z['closed'] and not z['remaining'];assert not cold or f()==z;g.add(h)
    z=json.loads((d/'X4LowFourSquare2V12Receipt.json').read_bytes());assert z['live']==b['live'] and bind(z,s,v)=={12};assert not cold or square(2,[12],True)==z;g.add(12)
    m=sorted(set(b['live'])-g);assert m==[6,10]
    return dict(scope=s,owner=v,live=b['live'],cut=sorted(g),remaining=m,budget_exponent=p['budget_exponent'],key=p['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4LowFourTwoReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
