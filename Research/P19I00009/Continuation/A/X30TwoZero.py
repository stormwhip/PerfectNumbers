"""Discharge x30's final V32587 height 6 by a complete mandatory-owner chain."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30TwoOne import run as prior
from X30CommonFactor import run as support
from X30SixDeep import run as deep,NODES,W6


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X30TwoOneReceipt.json').read_bytes()) and b['remaining']==[6]
    s=b['scope']+[b['owner'],6];domain=[2,8,10,12,16,18,22,26,28];cut=set()
    def bind(z,sc,w,live):
        assert z['scope']==sc and z['owner']==w and z['live']==live and z['new_original_exclusions']==[];r=z['results'];assert len({x['height'] for x in r})==len(r) and all(x['height'] in live and x['scope']==sc+[w,x['height']] for x in r);g={x['height'] for x in r if x['closed']};assert z['remaining']==sorted(set(live)-g) and z['closed']==(not z['remaining']);return g
    cfg=(('X30CommonFactor6Receipt.json',[12,16,18,22,26,28],False),('X30CommonFactor6H8Receipt.json',[8],False),('X30CommonFactor6H10CrtReceipt.json',[10],True))
    for name,hs,crt in cfg:
        z=json.loads((d/name).read_bytes());g=bind(z,s,W6,domain);assert g==set(hs) and not cut&g;cut|=g
        if cold:
            a=support(6,hs,crt);assert a['results']==[r for r in z['results'] if r['closed']] and bind(a,s,W6,domain)==g
    assert set(domain)-cut=={2};s=s+[W6,2]
    for i,(q,expect) in enumerate(zip(NODES,([2],[2],[]))):
        z=json.loads((d/f'X30SixDeep{i}Receipt.json').read_bytes());assert [r['height'] for r in z['results']]==z['live'] and z['remaining']==expect;bind(z,s,q,z['live']);assert not cold or deep(i,[],False,True)==z;s=s+[q,2]
    return dict(scope=b['scope'],owner=b['owner'],initial=[6],cut=[6],remaining=[],budget_exponent=b['budget_exponent'],key=b['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoZeroReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
