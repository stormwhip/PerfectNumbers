"""Complete reciprocal-envelope quadratic checks for h58 P2/Q14, Q20, Q22."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H60Lattice import bands,certify,make,digest
from H58Narrow import check,Carrier,P,Q

COUNTS={14:92,20:92,22:26}


def discover(b):
    saved=Carrier.carrier;wide=[]
    def wrapper(data,j,col,**kw):
        z=saved(data,j,col,**kw);assert z['complete']
        if z['open']:
            s,d,Z=data['blocks'][j];assert j==0 and d==13 and s==data['ts'][0]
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
    try:z=check(2,b,'hints')
    finally:Carrier.carrier=saved
    assert len(wide)==COUNTS[b] and z['scope']==[12,58,P,2,Q[2],b]
    assert not(z['free'] or z['named'] or z['interior'] or z['closed'])
    return z,wide


def run(b,generate=False):
    z,w=discover(b)
    f=HERE/(f'H58Lattice{b}.json' if generate or b!=22 else 'H60LatticeMore4.json')
    if generate:
        print(json.dumps(dict(scope=z['scope'],stage='windows',windows=len(w),bands=sum(len(list(bands(x))) for x in w),digest=digest(w))),flush=True)
        fixture=make(w);f.write_text(json.dumps(fixture,separators=(',',':'))+'\n',encoding='ascii')
    else:fixture=json.loads(f.read_bytes())
    out=certify(w,fixture)
    return dict(scope=z['scope'],**out,closed=not out['remaining'])


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('height',type=int,choices=COUNTS);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--discover',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    out=run(a.height,a.discover)
    if a.check:assert out['closed']
    print(json.dumps(out,sort_keys=True),flush=True)


if __name__=='__main__':main()
