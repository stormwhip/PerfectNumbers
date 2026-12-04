"""Price exactly A's anchor2/x12/D2 secondary square, using fully paid sigma(D²)."""
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ExteriorH6 as V
from BigPrime import load_registry

D=9117725871317006017050219141153446886792265763004580898521
Q=394294563260266765340774290421166497466281856973609780814779
J=719850697
DS=(3,19,37,12570529,10797109159,1187962900783,620028665425835620056541,Q)
JS=(306463,4687039969951093,1478243295823077539672966479,D)
P=Path(__file__).resolve().parent

def main():
    assert __debug__;sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--flavor',choices=('factors','baseline','paid','projection'),default='factors');a=p.parse_args()
    base=V.K.T.O.owner_registry(); extra=load_registry(P/'Anchor2D2Registry.json'); reg=lambda r:base(r) or extra(r)
    V.K.T.O.owner_registry=lambda:reg
    V.ROWS.clear();V.ROWS.update({19:30,V.T:2,V.S:6,V.A:2,J:12,D:2,Q:2})
    assert all(reg(r) for r in DS+JS)
    assert prod(DS)==V.R.C.sigma(D,2) and prod(JS)==V.R.C.sigma(J,12)
    X,z,d=V.state(V.ROWS)
    known=(306463,418699,10797109159,1187962900783,4687039969951093,620028665425835620056541,1478243295823077539672966479)
    paid=known+(12570529,15901,38167,38239)
    hs=known if a.flavor=='baseline' else paid
    assert all(d%r==0 and reg(r) for r in hs)
    if a.flavor=='factors':
        owners={r for r in tuple(V.K.T.O.primes(3000))+tuple(hs) if d%r==0}
        assert all(reg(r) for r in owners)
        parts=[(r,V.strip(V.R.C.sigma(r,e),V.ROWS.keys()|owners)) for r,e in V.ROWS.items()]
        parts=[(r,w) for r,w in parts if w>1]
        assert tuple(r for r,w in parts)==(V.S,Q)
        assert gcd(parts[0][1],parts[1][1])==1 and prod(w for r,w in parts)==V.strip(d,owners)
        anonymous=prod(w for r,w in parts)
        old_owners={r for r in tuple(V.K.T.O.primes(3000))+known if d%r==0}
        assert V.strip(d,old_owners)//anonymous==prod(set(paid)-set(known))
        print(json.dumps(dict(flavor=a.flavor,known_owners=len(old_owners),paid_owners=len(owners),known_anonymous_digits=len(str(V.strip(d,old_owners))),paid_anonymous_digits=len(str(anonymous)),sizes=[len(str(w)) for r,w in parts],product_check=True)))
        return
    t=V.K.T; prev=t.ratio;t.ratio=V.K.admissible_ratio
    targets=tuple(r for r,e in V.ROWS.items() if r>(V.B//X).bit_length()+1 and V.R.C.valuation(z,r)<e)
    if a.flavor=='projection':
        t.ratio=prev
        V.TARGETS=targets
        old,new,inter,gaps,cs,raw,ref,old_inter,checks=V.upper_windows(hs)
        print(json.dumps(dict(flavor=a.flavor,old=len(old),new=len(new),old_inner=old_inter,inner=sum(map(len,inter.values())), high_floor=len(str(int(raw/ref)))-1, exact_divisions_upper=checks, gaps=gaps, windows=[[list(ix),str(a),str(b)] for ix,(a,b) in new.items()])))
        return
    try:
        raw,ref,cs,loss,gap=t.cost(V.ROWS,targets,hints=hs,details=True)
    finally:t.ratio=prev
    V.TARGETS=targets
    E=prod(V.column_data(cs,X,z,d,V.K.admissible_ratio)[1].values())
    missing=V.strip(d,cs)
    B=V.B
    print(json.dumps(dict(scope=[2,6,2,J,12,str(D),2,str(Q),2],targets=list(map(str,targets)),gaps=gap,known_owners=list(map(str,cs)),floor=len(str(int(raw/ref)))-1,base=len(str(X*d))-1,topup=str(E),anonymous_fixed_digits=len(str(missing)),raw_floor=len(str(int(raw)))-1,flavor=a.flavor)))

if __name__=='__main__':main()
