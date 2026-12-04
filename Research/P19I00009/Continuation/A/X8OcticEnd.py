"""Close the final nested octic square in the x8 fixed-Euler tree."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8Further import branch,split,price,NEXT,OUT,Q,OWNER,sigma,certify,T
from GroupedPrice import lower

MARK=4249384889077


def run():
    sc,B,st,a,bank=branch(2,8);p=NEXT[8]
    _,st,a=next(v for v in split(B,st,a,p) if v[0]==2)
    f=OUT[p][2];assert sigma(p,2)==prod(f) and all(certify(q) for q in f)
    bank|=set(f);_,st,c=next(v for v in split(B,st,a,Q) if v[0]==2)
    assert sigma(OWNER,8)%MARK==0 and c.d%MARK==0 and certify(MARK)
    bank.add(MARK);old=T.cost;stat={}
    def grouped(rows,ts,hints=()):
        T.cost=old
        try:v,z=lower(T,rows,ts,hints)
        finally:T.cost=grouped
        stat.update(z)
        return None if v is None else (v,v,{})
    T.cost=grouped
    try:z=price(B,st,c,bank)
    finally:T.cost=old
    return dict(scope=sc+[p,2,Q,2],factor=MARK,price=z,grouped=stat,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8OcticEndReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
