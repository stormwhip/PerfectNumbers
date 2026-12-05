"""Complete h42 primary six using the actual ten residual secondary heights."""
import sys,json
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K
P=K.FS[6][-1];U=K.FS[6][-2];V=1926471898644288074773017798829
Q=68485424187876000128416138289315790405277
B=33008743004137222186611185757186048360478617073
C=3893282954952418484107852242805356763623980153244176232754015520276137711
FACT={(P,1):(2,5,101,661,46581823,121367,1159541),(P,2):(3,93225061,Q),
      (P,4):(11,80290831,106691434789450831,C),(U,2):(3,5737,569019037,V),
      (Q,2):(3,1759,3313,4079056237,1992503490022863007,B)}
AX={U:list(range(2,21,2)),V:list(range(2,13,2)),Q:[1,2,4,5,6,8,9,10],B:[1,2,4,5,6],C:[2,4]}
CHILD={(P,1):U,(P,2):Q,(P,4):C,(U,2):V,(Q,2):B}
LIVE=[1,2,4,5,6,8,9,10,12,13]


def check():
    r,s,h,p=K.setup(6);assert p==P;old=K.H.O.owner_registry();ec=K.H.registry(tuple(HERE/n for n in ('H42SixDoublePrime.json','H42SixQuarticPrime.json','H42SixEulerSquarePrime.json','H42OrdSquarePrimes.json')));K.H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    for (q,e),fs in FACT.items():assert prod(fs)==K.H.F.R.C.sigma(q,e) and all(K.H.O.owner_registry()(t) for t in fs)
    h=(*h,*(t for fs in FACT.values() for t in fs))
    def go(w,path,q):
        full=K.Z.exact_split(w,q,LIVE+[14,16,17,18] if q==P else AX[q]);dom=LIVE if q==P else full['spectrum'];out=[]
        for e in dom:
            x={**w,q:e};ss=path+[q,e];z=CHILD.get((q,e));out.append(go(x,ss,z) if z else K.Z.close_leaf(x,ss,h))
        assert all(i['closed'] for i in out);return dict(scope=path,split=full,domain=dom,leaves=out,closed=True)
    return go(r,s,p)


if __name__=='__main__':print(json.dumps(check()))
