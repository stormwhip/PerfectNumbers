"""Strict conditional x4 Q2 price cuts for two distinct compulsory-owner partitions."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowTwo import run as scan


def run(cold):
    d=Path(__file__).resolve().parent;p=json.loads((d/'X4LowFourEightReceipt.json').read_bytes());assert p['sextic_remaining']==[2,4,8];s=p['scope']+[p['sextic_owner'],2];r={}
    parts={331711:(('Upper',[46,48,52,58,60,66,70,72,76,78,82]),),418699:(('Lower',[8]),('Middle',[26,44,46,50,52]),('Upper',[54,56,58,60,64,66,68,70,72,74,78,80,82,84]))}
    for q,ps in parts.items():
        g=set();live=None
        for suf,cut in ps:
            z=json.loads((d/f'X4LowTwo{q}{suf}Receipt.json').read_bytes());assert z['scope']==s and z['owner']==q and z['new_original_exclusions']==[];assert live is None or live==z['live'];live=z['live'];ok=[x for x in z['results'] if x['closed']];assert [x['height'] for x in ok]==cut and set(cut)<=set(live) and not g.intersection(cut) and z['remaining']==[h for h in live if h not in cut] and all(x['scope']==s+[q,x['height']] for x in ok)
            if cold:
                a=scan(q,cut,False);assert a['scope']==s and a['owner']==q and a['live']==live and a['results']==ok and a['remaining']==z['remaining']
            g.update(cut)
        r[str(q)]=dict(scope=s,owner=q,live=live,cut=sorted(g),remaining=sorted(set(live)-g))
    assert r['331711']['remaining']==[6,10,12,16,18,22,28,30,36,40,42] and r['418699']['remaining']==[2,4,10,12,14,16,18,22,24,28,30,32,36,38,40,42]
    return dict(scope=s,sextic_owner=p['sextic_owner'],sextic_remaining=p['sextic_remaining'],branches=r,key=p['key'],budget_exponent=p['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2PriceCutReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
