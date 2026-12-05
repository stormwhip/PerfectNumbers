"""Exact quadratic extension for two high tertiary survivors under h60 P2/Q2 or Q4."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H60Lattice import bands,certify,make,digest
from Tertiary60 import verify,Carrier,C
from Tertiary60Next import AFTER
from TightBank import cost
from PrimeFilter import accepts
from Mid import P,Q


def discover(b,c):
    assert (b,c) in ((4,4),(2,10)) and c in AFTER[b]
    saved,output,price,filter0=Carrier.carrier,Carrier.output,Carrier.V.cost,Carrier.V.fermat
    wide=[]
    def wrapper(data,j,col,**kw):
        z=saved(data,j,col,**kw);assert z['complete']
        if z['open']:
            s,d,Z=data['blocks'][j];assert j==0 and d==13 and s==data['ts'][0]
            # The stock routine reports only the first 20 after the exact
            # count. Repartition its exhaustive envelope by disjoint coords.
            got=[]
            for ids,q in sorted(col.items()):
                one=saved(data,j,{ids:q},**kw)
                assert one['complete'] and len(one['remaining'])==one['open']
                got.extend(one['remaining'])
            assert len(got)==z['open'] and got[:20]==z['remaining']
            for ids,e,lo,hi,cl,ch,m in got:
                wide.append([e,list(ids),lo%m,lo,hi,Z,m,lo,hi,cl,ch,(hi-lo)//m+1,(ch-cl)//m+1])
        return z
    Carrier.carrier=wrapper
    if b==2:
        Carrier.output=lambda r,ts,n:output(r,(*ts,Q[2]),n)
        Carrier.V.cost,Carrier.V.fermat=cost,accepts
    try:z=verify(b,c,'carrier')
    finally:Carrier.carrier,Carrier.output,Carrier.V.cost,Carrier.V.fermat=saved,output,price,filter0
    assert len(wide)=={2:71,4:26}[b] and z['scope']==[12,60,P,2,Q[2],b,C[b],c]
    assert not(z['free'] or z['named'] or z['interior'] or z['closed'])
    return z,wide


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('secondary',type=int,choices=(2,4));g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--discover',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    b=a.secondary;c={2:10,4:4}[b];z,w=discover(b,c)
    f=HERE/f'H60LatticeMore{b}.json'
    if a.discover:
        print(json.dumps(dict(scope=z['scope'],stage='windows',windows=len(w),bands=sum(len(list(bands(x))) for x in w),digest=digest(w))),flush=True)
        fixture=make(w);f.write_text(json.dumps(fixture,separators=(',',':'))+'\n',encoding='ascii')
    else:fixture=json.loads(f.read_bytes())
    out=certify(w,fixture)
    if a.check:assert not out['remaining']
    rest=sorted(set(AFTER[b])-{c}) if not out['remaining'] else AFTER[b]
    assert rest
    print(json.dumps(dict(scope=z['scope'],**out,tertiary_closed=not out['remaining'],
                          tertiary_remaining=rest,secondary_closed=False,prior_required='Tertiary60Next.py --check'),sort_keys=True),flush=True)


if __name__=='__main__':main()
