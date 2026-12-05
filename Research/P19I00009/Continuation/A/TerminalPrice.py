"""Strict prices for forced large owner heights in x12/D1; no production hints."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import D1,H,P1F,registry,split,terminal
sys.path.insert(0,str(H/'A'))
from Scope import PAIRED
sys.path.insert(0,str(PAIRED))
from BanCost import T,admissible_ratio


def census(B,st,ar,named):
    cap=B//ar.x
    rows=dict(st.exact)
    targets=tuple(p for p,h in st.exact if p>cap.bit_length()+1 and ar.sigma%(p**h))
    hints=tuple(p for p in named if ar.d%p==0)
    assert targets and all(registry()(p) for p in hints)
    old,reg=T.ratio,T.O.owner_registry
    T.ratio,T.O.owner_registry=admissible_ratio,registry
    try:
        price=T.cost(rows,targets,hints=hints,details=True)
    finally:T.ratio,T.O.owner_registry=old,reg
    if price is None:
        # T.cost returns None precisely when a known forced owner has no
        # compatible ordinary height. Here Euler is fixed, so this is fatal.
        assert st.euler
        return dict(contradiction='no compatible ordinary owner height',closed=True)
    raw,refund,primes,loss,gaps=price
    assert st.euler and refund==1
    return dict(targets=list(targets),gaps=gaps,owners=len(primes),discounts=len(loss),
                floor=len(str(int(raw)))-1,closed=raw>B)


def run():
    assert __debug__
    text,B,st,ar,named,_=terminal(1)
    items=[]
    for e,child,a in split(B,st,ar,D1):
        items.append(dict(owner_height=e,**census(B,child,a,named.keys()|(set(P1F) if e==2 else set()))))
    assert [z['owner_height'] for z in items]==[2,6,8,10] and all(z['closed'] for z in items)
    return dict(scope=[2,6,2,719850697,12,1,2],closed=True,original_triple_closed=False,
                terminal_seed_sha256=sha256(text.encode('ascii')).hexdigest(),owner=D1,children=items)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true')
    a=p.parse_args();r=run()
    if a.check:assert r==json.loads(Path(__file__).with_name('TerminalPriceReceipt.json').read_bytes())
    print(json.dumps(r,indent=2,sort_keys=True))

if __name__=='__main__':main()
