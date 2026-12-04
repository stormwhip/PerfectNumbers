"""Refine the exact 18-pair primary x8 quartic grid with authenticated debts."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8QuarticGrid import run as grid,branch,price,P,Q,split,sigma,registry

H={P:{12:(2887,6709,76129),18:(73303,807197),28:(3590549,6540452999),30:(1303,5023,9859,1595819)},
   Q:{2:(389527,16944121819),6:(148471,4557490939),10:(42187487,),16:(470777023,),18:(31123,14327,13389263,1803617843379491),20:(148471,1168819,389527,4557490939)}}


def run():
    g=grid();sc,B,st,c,bank,ban=branch();assert g['scope']==sc
    res=[]
    for a,b in g['open']:
        _,s,u=next(v for v in split(B,st,c,P) if v[0]==a);_,s,d=next(v for v in split(B,s,u,Q) if v[0]==b)
        f=H[P].get(a,());h=H[Q].get(b,());assert sigma(P,a)%prod(f)==0 and sigma(Q,b)%prod(h)==0 and all(registry()(q) for q in f+h)
        res.append(dict(pair=[a,b],**price(B,s,d,bank|set(f+h),ban)))
    return dict(scope=sc,axes=[P,Q],live=g['open'],results=res,open=[z['pair'] for z in res if not z['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8QuarticTailReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
