"""Exact axes beneath the three surviving h16 paths."""
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Euler as H
from H26 import registry,O
from Close22 import close_leaf,exact_split

Z=113652362771413
ZF=(3,7,19,157,1489,2971,46610851858164799)
FF=(3,61,1237,1861,9913652585787498295711021,1736921924877790057574661436962714051514003111344627166633037730109749853402912837748795335265738173083608693473)
FP=(5,11,181,124319149411,207107147981,5548916282821,151783902087281)


LOW={1:(2,3,3,53,199,799510667),2:(7,13,19,79,168666697899872299730173),
     4:(5,16354691,97053410621,66877449934658092815432682183159939751),
     6:(197,51521,82123049,68100061,3743826080919635010628469,57540752844690654807105564983148245011),
     8:(7,13,19,79,168666697899872299730173,10243,1236050443,202173949,4777115260331090176483355769010819867544342078723573845355363023)}


DEEP={1:(2,11,13,63659,9264105608800051),2:(3,7,43,868267,9163828777,14490109,920344573,296905720627),
      4:(31,8132344107711868485876653171,3210257944974505554743982895929530475002642757478426622892316561)}


M=99689410174419041396553901
MF={1:(2,937,25301,2102527831175592323),2:(3,3312659500307854229866023649719671188710639931623901),
    4:(5,11,31,43781,409121,69211691,62780800730153405177214091,744265627620706215227124247384202378339279140795019336281)}


def setup(case):
    base,_,sq,_,h=H.ready()
    if case=='fixed':
        r,h,z=H.setup();r[H.C]=2;s=[12,16,H.P,2,H.Q,1,H.C,2];fs=(Z,);owner=Z
    elif case=='square':
        r={**sq,H.Q:2};s=[12,16,H.P,2,H.Q,2];fs=FF;owner=fs[-1]
    else:
        assert case=='four';r={**base,H.P:4};s=[12,16,H.P,4];fs=FP;owner=fs[-1]
    old=O.owner_registry();ec=registry(tuple(HERE/n for n in ('H16ResidualPrimes.json','H16FourLowPrimes.json','H16FourMiddlePrimes.json','H16FourDeepPrimes.json','H14H16ExtraPrimes.json','H14H16SquarePrimes.json','H16FourFinalPrimes.json')));O.owner_registry=lambda:lambda q:old(q) or ec(q)
    assert H.R.C.sigma(*s[-2:])%prod(fs)==0
    assert H.R.C.sigma(Z,2)==prod(ZF) and all(O.owner_registry()(q) for q in (*fs,*ZF))
    for e,v in LOW.items(): assert H.R.C.sigma(FP[-1],e)==prod(v) and all(O.owner_registry()(p) for p in v)
    for e,v in DEEP.items(): assert H.R.C.sigma(LOW[2][-1],e)==prod(v) and all(O.owner_registry()(p) for p in v)
    assert O.owner_registry()(M) and H.R.C.sigma(H.P,4)%M==0
    for e,v in MF.items(): assert H.R.C.sigma(M,e)==prod(v) and all(O.owner_registry()(p) for p in v)
    return r,s,(*h,M,*fs,*ZF,*(p for family in (LOW,DEEP,MF) for v in family.values() for p in v)),owner


def check(case):
    r,s,h,p=setup(case)
    if case=='four': p=M
    domain={'fixed':list(range(2,31,2)),'square':[1,2,4],
            'four':[1,2,4,5,6,8,9,10,12,13,14,16,17]}[case]
    sp=exact_split(r,p,domain);leaves=[]
    for e in domain:
        w={**r,p:e};path=s+[p,e]
        if case=='four' and e in MF:
            q=MF[e][-1];axis=exact_split(w,q,{1:list(range(2,23,2)),2:[1,2,4,5,6,8],4:[1,2,4,5,6]}[e])
            kids=[close_leaf({**w,q:j},path+[q,j],h) for j in axis['spectrum']]
            assert all(x['closed'] for x in kids)
            leaves.append(dict(scope=path,split=axis,children=kids,closed=True))
        else:leaves.append(close_leaf(w,path,h))
    assert all(x['closed'] for x in leaves)
    return dict(scope=s,split=sp,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check(sys.argv[1])))
