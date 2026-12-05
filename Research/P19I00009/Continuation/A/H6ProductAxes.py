"""Transport certified Phi_7 factors to the x6 and x20 original anchor-2 triples."""
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'F'))
from Close22 import close_leaf,exact_split
from H26 import registry,E,O,R

P=719850697
Q=546986008218120616243687289
F=(29,1471,5963039547462733807597,Q)
SQUARE=(30367,9852593051219874018864080567669395444186260054133)
FOURTH=(207967891,430435994768605968108246526162247077033384792728316688471242025186565953708126754706093182991582231)
T=243270318891483838103593381595151809701
S=1517447385988826624856071573502814124388188817307601190223067900871037679977
A=43534329360652033


DEEP1=(2,13,71,247175082296594077,21593058485727182811903078677)
DEEP2=(3,43,3115357385059303,1687999501005904807843,143097218223408142672973029221249793851074487028026207026803)


def setup(x):
    assert x in [6,20]
    r={19:30,T:2,S:6,A:2,P:x}
    assert R.C.sigma(19,30)==T and R.C.sigma(T,2)%S==0 and R.C.sigma(A,2)%P==0
    # A and P are exact coordinates of the original triple, not free assumptions.
    reg=registry((HERE/'H6NewPrimes.json',HERE/'H6NewChildPrimes.json',HERE/'H6NewDeepPrimes.json'))
    O.owner_registry=lambda:reg
    assert R.C.sigma(SQUARE[-1],1)==prod(DEEP1) and R.C.sigma(SQUARE[-1],2)==prod(DEEP2)
    h=(*F,*SQUARE,*FOURTH,*DEEP1,*DEEP2,181,499,15901,38167,38239,418699,9163816273,18848953)
    assert all(reg(q) for q in h)
    assert R.C.sigma(P,6)==prod(F) and R.C.sigma(P,x)%prod(F)==0
    assert R.C.sigma(Q,2)==prod(SQUARE) and R.C.sigma(Q,4)==prod(FOURTH)
    return r,[2,6,2,P,x],h


def check20():
    import subprocess
    r,s,h=setup(20)
    parent=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6Parent.py'),'2','20']))
    assert parent['scope']==s and dict(parent['rows'])==r and parent['bans']==[5,7]
    def cover(rows,path,p,domain):
        ax=exact_split(rows,p,domain);kids=[]
        for e in ax['spectrum']:
            w={**rows,p:e};child=path+[p,e]
            bans=[b for b in parent['bans'] if R.C.sigma(p,e)%b==0]
            if bans:z=dict(scope=child,closed=True,forbidden_output=bans)
            elif p==Q and e==2:z=cover(w,child,SQUARE[-1],[1,2,4,5,6,8,9])
            elif p==Q and e==4:z=cover(w,child,FOURTH[-1],[2,4])
            elif p==SQUARE[-1] and e==1:z=cover(w,child,DEEP1[-1],list(range(2,15,2)))
            elif p==SQUARE[-1] and e==2:z=cover(w,child,DEEP2[-1],[2,4,6])
            else:z=close_leaf(w,child,h)
            assert z['closed'] and z['scope']==child
            kids.append(z)
        return dict(scope=path,split=ax,leaves=kids,closed=True)
    return cover(r,s,Q,[1,2,4,5,6,8,9,10,12,13,14,16,17,18])


if __name__=='__main__':print(json.dumps(check20()))
