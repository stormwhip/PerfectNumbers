"""Two cubic parents are paid by distinct, forced large ordinary children."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent; OLD=HERE.parents[1]/'Conserved2400/D';sys.path.insert(0,str(OLD))
from Summary import banks,pricebank,getk,A,C,D,X,p,s,B,Transfer
from math import gcd,isqrt
from functools import cache
from fractions import Fraction

def val(z,t):
    n=1
    while z%t==0:n*=t;z//=t
    return n

def improved():
    a,b=39,20
    raw=pricebank(a,b)
    gs=banks(a,b)
    for r,t in ((14716545665249,138902479),(325315045204823183,104638903)):
        assert t>10**8 and t%31!=30 and gcd(t,D*X)==1 and all(t%d for d in range(2,isqrt(t)+1))
        assert (r*r+r+1)%t==0 and all(t not in g for g in gs)
        deficit=max(f for (base,i,j),f in raw[0].items() if base==r)
        h=2
        while X*t**h<=B:
            z=(t**(h+1)-1)//(t-1);flow=val(z,p)*val(z,s)
            assert t**(h*b)*deficit.denominator>=deficit.numerator*flow**a
            h+=2
        del gs[0][r]
    return gs

def run():
    sys.path.insert(0,str(HERE.parent/'Literature'));import Euler as E
    E.banks=lambda a,b:improved();out=E.run();base=json.loads((OLD/'Reserved.json').read_bytes())['remain'];res=out['remaining_by_exact_alpha'];left=set(tuple(x) for v in res.values() for x in v)
    return {'frozen':'32fec6a0cdc70ac96ed735ed4d9f33f792b2554b','removed_from_78':sorted(set(map(tuple,base))-left),'remain':sorted(left),'remaining_by_exact_alpha':res}
if __name__=='__main__':
    assert __debug__;result=json.loads(json.dumps(run()));print('remain',len(result['remain']));f=HERE/'Rebate.json'
    if '--record' in sys.argv:f.write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf8')
    else:assert result==json.loads(f.read_bytes())
