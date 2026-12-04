"""Credit exactly original (2,719850697,30) after both complete typed partitions."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LowerFive import run as lower_five
from X30LowerTwo import run as lower_two
from X30LowerOne import run as lower_one
from X30TwoNine import run as two_nine
from X30TwoEight import run as two_eight
from X30TwoSeven import run as two_seven
from X30TwoFive import run as two_five
from X30TwoThree import run as two_three
from X30TwoOne import run as two_one
from X30TwoZero import run as two_zero
from Scout import compute as seed

ROOT=[2,6,2,719850697,30]


def run(cold):
    d=Path(__file__).resolve().parent;s=json.loads((d/'X30SplitReceipt.json').read_bytes());p=s['owner'];assert s['scope']==ROOT and p==54251 and len(s['live'])==33 and sorted(map(int,s['results']))==s['live'] and [h for h in s['live'] if not s['results'][str(h)]['closed']]==s['open']
    assert not cold or seed(30,[])==s
    stages=(('X30LowerFive',lower_five,[16,18,22,26,28,30,36]),('X30LowerTwo',lower_two,[6,10,12]),('X30LowerOne',lower_one,[8]))
    def load(n,f):
        z=json.loads((d/f'{n}Receipt.json').read_bytes());assert z==dict(f(cold),cold=False) and z['key']==[19,30] and z['budget_exponent']==2400 and z['new_original_exclusions']==[];return z
    h=s['open']
    for name,f,cut in stages:
        z=load(name,f);assert z['scope']==ROOT and z['owner']==p and z['initial']==h and z['cut']==cut and set(cut)<=set(h);h=sorted(set(h)-set(cut));assert z['remaining']==h
    assert h==[2];sc=ROOT+[p,2];w=32587;h=list(range(2,89,2));live=h.copy()
    for name,f,cut in (('X30TwoNine',two_nine,None),('X30TwoEight',two_eight,[12]),('X30TwoSeven',two_seven,[16]),('X30TwoFive',two_five,[24,28]),('X30TwoThree',two_three,[18,22]),('X30TwoOne',two_one,[30,36]),('X30TwoZero',two_zero,[6])):
        z=load(name,f);assert z['scope']==sc and z['owner']==w and z.get('initial',z.get('live'))==h and (len(z['cut'])==35 if cut is None else z['cut']==cut) and set(z['cut'])<=set(h);h=sorted(set(h)-set(z['cut']));assert z['remaining']==h
    assert h==[];orig=ROOT[2:];old=json.loads((d.parents[1]/'Coverage.json').read_bytes());assert old['key']==[19,30] and orig in old['h6_triples_remaining']
    return dict(key=[19,30],budget_exponent=2400,cold=cold,scope=ROOT,original_triple=orig,closed=True,primary_owner=p,primary_live=s['live'],primary_remaining=[],terminal_owner=w,terminal_live=live,terminal_remaining=[],new_original_exclusions=[orig])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('OriginalX30ClosureReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
