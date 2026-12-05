"""Close the last x4 primary-octic square using exact paid geometry and CRT."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4OcticTail import state,G
from X4Parity import blocks
from PriceMitm import small_rows
import D2
from Carrier import scan


def run():
    sc,B,st,c,bank,ban=state(2,2);n={q:G.T.R.C.valuation(c.d,q) for q in bank if c.d%q==0};assert all(G.cert(q) for q in n)
    b=blocks(st,c,n);assert [k for k,Z in b]==[9,7]
    rows=dict(st.exact);ts=tuple(q for q,j in st.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**j)
    g=G.discount_gate(B,rows,c,n);old=D2.small_rows;D2.small_rows=small_rows
    try:z,U=D2.geometry(B,rows,c,ts,n,b,lambda q,k:g(q,k) and q not in ban and all(G.sigma(q,k)%r for r in ban))
    finally:D2.small_rows=old
    assert not z['interior'] and z['counts']['named_placement']==0 and z['counts']['ordinary_placement'][:2]==[0,0]
    k,Z=b[1];w=scan(ts,k,Z,U[2],z['merged'][1],1000001,128,36000000,z['geometry_order_pairs'][1],False,True,True)
    assert not(w['guarded'] or w['oversize'] or w['divisors'])
    return dict(scope=sc,blocks=[k for k,z in b],counts=z['counts'],carrier=w,closed=True,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4OcticLastReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
