"""Cold post-r16 h16 exact primary-square child cover, 15 to 3; not whole."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child14,H16Children824Whole,H16Post,H16PostCarrier,H16PostTen
from H16SquareRoles import H,P,R
from H20Whole import check

OLD=(('H16ChildSupport','excluded_exact',{62,68,74,78}),('H16HighChild','exact_heights_excluded',{44,56,60}),
     ('H16MediumChild','exact_heights_excluded',{26,34}),('H16LargeChild','exact_heights_excluded',{22,40,52,70,72}),
     ('H16MoreCarrier','exact_heights_excluded',{12,18,30}),('H16Extra','exact_heights_excluded',{42,46,58,66}))
PARENT=[2,4,6,8,10,14,24,28,32,36,38,48,50,54,64]


def run(*,receipts_only=False):
    assert __debug__
    k=[18,H,P,2];old=[];new=[]
    def load(n):return json.loads((HERE/f'{n}Receipt.json').read_bytes())
    def bind(n,z,st):st.append(check(f'{n}Receipt.json',z));return z
    a=bind('H16Child',load('H16Child'),old);assert a['scope']==k and a['owner']==R and a['tail']==167
    live=set(a['remaining']);assert live==set(range(2,75,2))|{78}
    for n,f,es in OLD:
        z=bind(n,load(n),old);assert z['scope']==k and set(z[f])==es and es<=live
        live-=es
    for n,e in (('H16Twenty',20),('H16ExtraCarrier',16)):
        z=bind(n,load(n),old);assert z['scope']==k+[R,e] and z['closed'] and e in live;live.remove(e)
    assert sorted(live)==PARENT
    # Only post-r16 leaves replay here; parent arithmetic stays in r16 packets.
    for n,fn,es in (('H16Post',H16Post.run,{38,48,50,54,64}),('H16PostCarrier',H16PostCarrier.run,{28,32,36})):
        z=bind(n,load(n) if receipts_only else fn(),new);assert z['scope']==k and set(z['exact_heights_excluded'])==es and es<=live;live-=es
    for n,fn,e in (('H16PostTen',H16PostTen.run,10),('H16Child14',H16Child14.run,14),
                   ('H16Child24Whole',lambda:H16Children824Whole.run(24),24),('H16Child8Whole',lambda:H16Children824Whole.run(8),8)):
        z=bind(n,load(n) if receipts_only else fn(),new);assert z['scope']==k+[R,e] and z['closed'] and e in live;live.remove(e)
    assert live=={2,4,6}
    return dict(scope=k,owner=R,parent_remaining=PARENT,new_exact_heights_excluded=sorted(set(PARENT)-live),
                remaining=sorted(live),parent_receipt_bindings=old,cold_stages=new,closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true')
    ap.add_argument('--bind-receipts',action='store_true',help='only assemble already cold-verified leaf receipts');a=ap.parse_args()
    assert not (a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H16PostComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
