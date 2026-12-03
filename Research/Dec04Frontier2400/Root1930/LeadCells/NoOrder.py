"""Missing ordinary supply to a fixed prime with no affordable odd order. Euler already fixed."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ManyH6 import R,ANCHOR,prepare,P
from math import prod

def fixed(rows,r,reg):
    anchor_rows=rows;assert __debug__ and all(reg(p) for p in [*anchor_rows,r]);out=prod(R.C.sigma(p,e) for p,e in anchor_rows.items());v=R.C.valuation(out,r);assert v>=1 and r not in anchor_rows
    # This bound is valid for all remaining ordinary heights in *any* extension of the four rows.
    cap=R.B//prod(p**e for p,e in anchor_rows.items());lim=cap.bit_length()+1;assert ANCHOR%4==1 and sum(e%2 for e in anchor_rows.values())==1 and r>lim
    orders=[d for d in range(3,lim+1,2) if (r-1)%d==0];assert not orders
    # Consequently the extra ordinary rows supply zero r-adic valuation. sigma(r^e)=1 mod r too. Therefore its only possible exact height is the fixed incoming v.
    assert v%2;return dict(receiver=r,fixed_incoming=v,affordable_length_bound=lim,ordinary_orders=orders,closed=True)
def check():
    reg=prepare();out=[]
    for a in (1,5):
        rows={19:30,R.T:2,R.SECOND[2]:6,ANCHOR:a};out.append(dict(f=2,h=6,anchor_height=a,**fixed(rows,1932209,reg)))
    return out
if __name__=='__main__':print(json.dumps(check()))
