"""R18 additive exact h6/P² and primary-axis cuts; leave all second cells open."""
import argparse,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2ReceiptMerge import run as r17,P,R
from H6R6Axis import A,AXIS as AAXIS
from H6R6Nested import AX,FACT
from H6OtherPrimary import AXIS,PREV
from LowPacket import child


def combine(old,r6,odd,even=()):
    assert __debug__;x=[18,6,P,2];y=x+[R,6];qv=AX[2][1]
    assert old==json.loads((HERE/'H6P2ReceiptMergeReceipt.json').read_bytes())
    assert r6==dict(key=[19,30],scope=y,owner=A,strict_naked_tail=67,initial=AAXIS,excluded=AAXIS,remaining=[],closed=True,
                    downstream_A2=dict(scope=y+[A,2],owner=FACT[2][-1],strict_naked_tail=38,initial=qv,excluded=qv,remaining=[],closed=True),whole_second_cells_closed=[])
    exact=old|dict(excluded=old['initial'],remaining=[],closed=True,replayed_children=[2,4,6,8,10])
    assert sorted(old['excluded']+[6])==old['initial']
    a=[5,13,17];assert (odd['scope'],odd['owner'],odd['initial'],odd['strict_naked_tail'],odd['previous_cuts'],odd['excluded'])==([18,6],P,AXIS,78,sorted(PREV),a)
    assert [(d['scope'],d['closed'],d['floor']) for d in odd['results']]==[([18,6,P,e],c,f) for e,c,f in ((17,True,2890),(13,True,2768),(5,True,2417),(1,False,2175))]
    ec=set()
    for rec in even:
        assert (rec['scope'],rec['owner'],rec['initial'],rec['strict_naked_tail'],rec['previous_cuts'])==([18,6],P,AXIS,78,sorted(PREV))
        direct={d['scope'][-1] for d in rec['results'] if d['closed']}
        by_linear={d['scope'][-1] for d in rec.get('linear',()) if d['closed']}
        assert not direct.intersection(by_linear)
        cuts=sorted(direct|by_linear);assert cuts==rec['excluded'] and not ec.intersection(cuts)
        for d in rec['results']:
            e=d['scope'][-1];assert d['scope']==[18,6,P,e] and e%2==0 and e in AXIS and e not in PREV and e!=2
            if not d['closed']:continue
            if 'support' in d:assert d['support']['closed']
            elif 'strict_roles' in d:
                assert d['strict_roles']==['exterior_named','exterior_unnamed','interior','other'] and d['other_floor']>=2400
                assert d['counts']==dict(exterior_named=0,exterior_unnamed=0,interior=0)
            else:assert 'reason' in d  # Exact pair checker may return its stricter certificate earlier.
        for z in rec.get('linear',()):
            e=z['scope'][-1];assert z['scope']==[18,6,P,e] and z['closed_exterior'] and z['closed_interior'] and z['interior_remaining']==0
            ds=[d for d in rec['results'] if d['scope']==z['scope']];assert len(ds)==1 and {'exterior_named','other'}<=set(ds[0]['strict_roles'])
            assert ds[0]['counts']['exterior_named']==0 and ('scan' not in z or z['scan']['closed'])
        ec.update(cuts)
    more=sorted({2,*a,*ec});v=sorted(set(AXIS)-PREV-set(more));assert v
    return dict(key=[19,30],scope=[18,6],owner=P,strict_naked_tail=78,initial=AXIS,prior_excluded=sorted(PREV),additional_excluded=more,
                excluded=sorted(PREV.union(more)),remaining=v,closed=False,exact_P2=exact,whole_second_cells_closed=[])


def run(receipts=False):
    old=r17()  # Frozen independently-cold R2/R4/R8/R10 baseline, not re-run here.
    names=('H6R6WholeReceipt.json','H6OtherPrimaryOddReceipt.json','H6OtherPrimaryEvenReceipt.json')
    frozen=tuple(json.loads((HERE/n).read_bytes()) for n in names)
    if receipts:r=frozen
    else:
        with ThreadPoolExecutor(max_workers=2) as ex:
            r6=ex.submit(child,'H6R6Whole.py');odd=ex.submit(child,'H6OtherPrimary.py','--price','17','13','5','1')
            even=ex.submit(child,'H6OtherPrimaryEven.py');r=(r6.result(),odd.result(),even.result())
        assert r==frozen
    return combine(old,r[0],r[1],(r[2],))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--receipts',action='store_true');a=p.parse_args()
    z=run(a.receipts);assert z==json.loads((HERE/'H6P2WholeR18Receipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
