"""Reconstruct exact rows of all five live h14 prefixes."""
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H14Euler as H
from Close22 import close_leaf,exact_split

FIX=(3,1014973,242059,8765150974654654516513,8706593929789454006099224921805086095326398218294072273692335697059)
FIX2=(3,7,1968193,1834043372059127282041366756675102485178276470443871833360490289666322257690704944665135072081411573749206149369061872632115897)
SIX=(71,6974157779,2585216468739529942623167,169493029470862184465853844562964824817348209700996253279075610579571886985110072555255683996594104182900673735512085877979622573415577786405981199)
QUARTIC=(1601,4021,107101,15315242401,1236928391,2975653181,25871529701,931459047241,5828382180666871751)
U=10547564603406781


UF={1:(2,7,753397471671913),2:(3,397,414474454321,312979,720078194347),
    4:(5,11,101,1378961,33188973347092560326935531,48683176914887124844671220061),
    6:(29,47480487207031454683266437102188981504294814463321706738857709105907367325802756278564315624703),
    8:(3,3,397,1153,1801,25309,414474454321,312979,720078194347,930153366250939,9389000059554810584222436676049391434443384162423660594226250997627747)}


def setup(path):
    base,_,_,_=H.setup();r=base.copy();s=[12,14]
    rg=H.registry(tuple(HERE/n for n in ('H14Primes.json','H14EulerPrimes.json','H14H18DescPrimes.json','H14H16ExtraPrimes.json','H14H16SquarePrimes.json','H14SharedPrimes.json','H14SharedSquarePrime.json')));H.O.owner_registry=lambda:rg
    for p,e in zip((H.P,H.Q,H.C),path):
        assert e in H.E.split(r,p);r[p]=e;s.extend([p,e])
    for p,e,fs in [(H.P,6,SIX),(H.C,2,FIX),(FIX[-1],2,FIX2),(H.Q,4,QUARTIC)]:
        assert H.R.C.sigma(p,e)%prod(fs)==0 and all(rg(q) for q in fs)
    for e,fs in UF.items(): assert H.R.C.sigma(U,e)==prod(fs) and all(rg(q) for q in fs)
    assert H.R.C.sigma(UF[2][-1],2)==3*541*319477884149572385059 and rg(319477884149572385059)
    return r,s,(319477884149572385059,*H.F,*H.G,*H.L,*FIX,*FIX2,*SIX,*QUARTIC,*(p for v in UF.values() for p in v))


def check(path):
    r,s,h=setup(path);p,dom={(2,1,2):(FIX[-1],[2,4,6,8]),(6,):(SIX[-1],[2]),(10,):(U,[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22])}[path]
    ax=exact_split(r,p,dom);kids=[]
    for e in dom:
        w={**r,p:e};child=s+[p,e]
        if path==(2,1,2) and e==2:
            q=FIX2[-1];sub=exact_split(w,q,[2]);v=close_leaf({**w,q:2},child+[q,2],h)
            assert v['closed'];kids.append(dict(scope=child,closed=True,split=sub,children=[v]))
        elif path==(10,) and e==2:
            q=UF[2][-1];sub=exact_split(w,q,list(range(2,29,2)));out=[]
            for j in sub['spectrum']:
                a={**w,q:j};cp=child+[q,j]
                if j==2:
                    v=319477884149572385059;ax2=exact_split(a,v,list(range(2,17,2)))
                    leaves=[close_leaf({**a,v:k},cp+[v,k],h) for k in ax2['spectrum']]
                    assert all(x['closed'] for x in leaves);out.append(dict(scope=cp,split=ax2,children=leaves,closed=True))
                else:out.append(close_leaf(a,cp,h))
            assert all(v['closed'] for v in out);kids.append(dict(scope=child,split=sub,children=out,closed=True))
        else:kids.append(close_leaf(w,child,h))
    assert all(v['closed'] for v in kids)
    return dict(scope=s,split=ax,leaves=kids,closed=True)


if __name__=='__main__':print(json.dumps(check(tuple(map(int,sys.argv[1:])))))
