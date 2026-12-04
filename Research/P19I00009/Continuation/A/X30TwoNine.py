"""Strict x30 root h2 mandatory 32587 refinement, retaining nine conditional heights."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LowerOne import run as parent
from X30LastAxis import run as primary,V
from X30TwoOwners import run as nested,WR


def run(cold):
    p=Path(__file__).resolve().parent;b=parent(False);assert b==json.loads((p/'X30LowerOneReceipt.json').read_bytes()) and b['remaining']==[2];s=b['scope']+[b['owner'],2];q=V[2];good=set();live=list(range(2,89,2))
    def bind(fn,fn_run,sc,owner,domain):
        z=json.loads((p/fn).read_bytes());assert z['scope']==sc and z['owner']==owner and z['live']==domain and z['new_original_exclusions']==[];assert not cold or fn_run()==z
        R=z['results'];assert len({x['height'] for x in R})==len(R) and all(x['height'] in domain and x['scope']==sc+[owner,x['height']] for x in R);cut={x['height'] for x in R if x['closed']};assert z['remaining']==sorted(set(domain)-cut);return cut
    lo=list(range(2,25,2));hi=list(range(26,89,2));good|=bind('X30LastAxis2PartialReceipt.json',lambda:primary(2,lo),s,q,live);good|=bind('X30LastAxis2UpperReceipt.json',lambda:primary(2,hi),s,q,live)
    for h,dom,part in ((4,[6,10,12,16,18,22,28,30],[6,10,12]),(10,[2,4,8,10,12,14],[2])):
        a=bind(f'X30TwoOwners{h}Receipt.json',lambda:nested(h,[],False),s+[q,h],WR[h],dom)
        c=bind(f'X30TwoOwners{h}CrtReceipt.json',lambda:nested(h,part,True),s+[q,h],WR[h],dom);assert set(dom)==a|c and not a&c;good.add(h)
    rem=sorted(set(live)-good);assert rem==[6,12,16,18,22,24,28,30,36]
    return dict(scope=s,owner=q,live=live,cut=sorted(good),remaining=rem,new_original_exclusions=[],cold=cold,budget_exponent=b['budget_exponent'],key=b['key'])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoNineReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
