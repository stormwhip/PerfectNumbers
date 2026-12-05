"""Factor axes from the original x6 seed, using only its own support bans."""
import json,sys,subprocess
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H6ProductAxes as K
from Close22 import close_leaf,exact_split

Q=K.Q;L=K.SQUARE[-1];J=K.FOURTH[-1];U,V=K.DEEP1[-1],K.DEEP2[-1];G=K.F[-2]
NEW={(G,2):(3,2650473261046131571,4471885727880665693211439),
 (U,4):(16300430882501,20590818151,2726977631678761,21849862602941,10870603880337811817696190575725980322683473807150183290937731),
 (U,6):(32789,8425921615640327), (V,4):(61,56431,4363579025621,858124047551),
 (L,4):(164341,697381,17330051,224591651,1242638985500847161,59950949907532573935541),
 (L,6):(4204534657,3964157,3940167071,44666947543,2278844765177,345622851501320913521,395928154278184786801043080367287393044054063457329502199091768839830747756636970546994854057405277127529563877989961793030118559302788023595684889571263718861578925762183232755365515511180703737510667971217344588727769331207),
 (J,2):(3,727,61723,70010701,768957373,26276631065529311581,52874832150028746619)}


def setup():
    r,s,h=K.setup(6);par=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6Parent.py'),'2','6']))
    assert par['scope']==s and r==dict(par['rows']) and par['bans']==[5] and par['seven_implies_v3_two']
    old=K.O.owner_registry();ec=K.registry((HERE/'X6DescPrimes.json',));K.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    for (p,e),fs in NEW.items():assert K.R.C.sigma(p,e)%prod(fs)==0 and all(K.O.owner_registry()(q) for q in fs)
    return r,s,(*h,*(q for fs in NEW.values() for q in fs))


AX={():Q,(2,):L,(4,):J,(8,):L,(10,):G,(2,1):U,(2,2):V}
for prefix,pe in [((10,2),(G,2)),((4,2),(J,2)),((2,4),(L,4)),((2,1,4),(U,4)),((2,1,6),(U,6))]:AX[prefix]=NEW[pe][-1]
HOLD={(10,2,2),(4,2,2),(2,4,2),(2,1,4,2),(2,1,6,2),(2,1,6,4)}


def check():
    rows,root,h=setup();axes=[];leaves=[];live=[]
    def visit(r,s,seq):
        p=AX[seq];sp=exact_split(r,p,K.E.split(r,p));axes.append(dict(scope=s,**sp))
        for e in sp['spectrum']:
            path=s+[p,e];w={**r,p:e};prefix=seq+(e,)
            if prefix in HOLD:live.append(path);continue
            if K.R.C.sigma(p,e)%5==0:
                leaves.append(dict(scope=path,closed=True,forbidden_output=5));continue
            if prefix in AX:visit(w,path,prefix);continue
            if prefix in ((6,),(20,)):
                # 7 is forced, hence the inherited conditional abundance ban forces v3=2.
                assert K.R.C.sigma(Q,e)%7==0 and K.E.state(w)[2]%9==0
                w[3]=2;path=path+[3,2]
            leaves.append(close_leaf(w,path,h))
    visit(rows,root,())
    assert len(live)==len(HOLD) and all(v['closed'] for v in leaves)
    return dict(scope=root,axes=axes,remaining=live,leaves=leaves,closed=False)


if __name__=='__main__':print(json.dumps(check()))
