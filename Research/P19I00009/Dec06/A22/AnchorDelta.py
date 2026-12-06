"""Cold anchor-22, x=2 local supplement. No whole triple is assumed closed."""
import argparse,json,sys,time
from pathlib import Path
from functools import cache
from math import prod
HERE=Path(__file__).resolve().parent
P19=HERE.parents[1]; A=P19/'Continuation'/'A'; F=A.parent/'F'
sys.path[:0]=[str(A),str(F)]
import H6RootAxisCuts as H
from Close22 import close_leaf,exact_split
from FactorAxes import verify_prime
from H26 import O,R,E

BASE=[2,6,8,10,12,16,18,20,22,26,28,30,32,36,38,40,42,46,48]
SCOPE=[2,6,22,47,2]; ROOT=61
BOOK=json.loads((HERE/'A22Pock.json').read_bytes())
RAW=dict(json.loads(x) for x in (HERE/'A22Scout.jsonl').read_bytes().splitlines())

def assess(r,s,h):
    try:return close_leaf(r,s,h)
    except (AssertionError, NotImplementedError) as error:
        if error.args!=(('open_leaf',s),):
            return dict(scope=s,closed=False,guard=type(error).__name__)
        return dict(scope=s,closed=False)


def work(selected,depth,late=False):
    _,_,fixed=H.K.setup()
    reg=O.owner_registry()
    book=BOOK | (json.loads((HERE/'A22LatePock.json').read_bytes()) if late else {})
    @cache
    def prime(q):return verify_prime(q,book,reg) if str(q) in book else reg(q)
    O.owner_registry=lambda:prime
    z=H.K.json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(A/'H6Parent.py'),'22','2']))
    rows=dict(z['rows']); assert z['scope']==SCOPE and 5 in z['bans'] and R.C.sigma(47,2)==37*61
    assert len(BASE)==len(set(BASE)) and set(selected)<=set(BASE)<=set(E.split(rows,ROOT))
    out=[]
    for h in selected:
        sr=SCOPE+[ROOT,h];rr={**rows,ROOT:h}
        factors=RAW[h]; assert R.C.sigma(ROOT,h)==prod(q**e for q,e,_ in factors)
        known=tuple(q for q,_,_ in factors if prime(q))
        hints=(*fixed,*known,37,61,13,3);result=assess(rr,sr,hints)
        if not result['closed'] and depth:
            d=E.state(rr)[2]
            eligible=[q for q in known if q not in rr and R.C.valuation(d,q)==1 and q>200]
            if eligible:
                p=max(eligible);axis=exact_split(rr,p,E.split(rr,p));leaves=[]
                for e in axis['spectrum']:
                    s=sr+[p,e];r={**rr,p:e};rec=assess(r,s,hints);leaves.append(rec)
                result=dict(scope=sr,closed=all(r['closed'] for r in leaves),split=axis,leaves=leaves,
                            remaining=[r['scope'] for r in leaves if not r['closed']])
        print(h,result,flush=True,file=sys.stderr);out.append(result)
    assert [r['scope'] for r in out]==[SCOPE+[ROOT,h] for h in selected]
    return dict(scope=SCOPE,historical_remaining=BASE,checked=selected,results=out,
                excluded=[h for h,z in zip(selected,out) if z['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('heights',type=int,nargs='*');p.add_argument('--depth',type=int,choices=[0,1],default=1)
    p.add_argument('--late',action='store_true')
    a=p.parse_args();print(json.dumps(work(a.heights or BASE,a.depth,a.late),sort_keys=True))
