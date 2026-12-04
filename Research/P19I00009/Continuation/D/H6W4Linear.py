"""Prepaid linear Euler proof geometry of h6 P²/R²/W^4 only."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6WRemaining import P,R,W,Axis,Scope,init,scope,prime,hints_for,sigma,T,S
from H18Linear import bank
from H6SquareRoles import interior,exterior
from LowPacket import child
from LowF18 import support

KEY=[18,6,P,2,R,2,W,4]

def context():
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:2,W:4}
    assert sigma(P,2)%R==0 and sigma(R,2)==3*W and all(prime(q) for q in rows)
    h=tuple(Scope.factors(6))+hints_for(2)+tuple(Scope.O.primes(3000))
    s=support(rows,h,auth=prime);assert not s['closed'] and s['bans']==[5]
    a=bank(rows,tuple(q for q in h if q not in rows),(T,S,R,W),(5,))
    assert a[4:6]==((T,S,R,W),(17,5,1,3)) and [d for d,_,_ in a[-1]]==[19,5]
    return a

def exterior_w4(z,cap,*,detail=False,tail=False,split=False):
    h=None
    if tail:
        h1=child('../E/H1CarrierTail.py','--check')
        assert h1['scope']==[18,1,0] and h1['exact_tail_t_return']==8
        Z=sigma(T,18)//(19*S)
        assert z[0]>=19**30*T**18*S and z[-1][0][0:2]==(19,Z)
        h=(Z,8)
    return exterior(*z,cap,details=detail,carrier_tail=h,split_by_return=split)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('role',choices=('interior','exterior'));p.add_argument('--cap',type=int,default=3000000);p.add_argument('--boxes',action='store_true');p.add_argument('--tail',action='store_true');p.add_argument('--split',action='store_true');a=p.parse_args()
    assert 0<=a.cap<=6000000
    z=context()
    if a.role=='interior':r=interior(*z,a.cap,boxes=a.boxes)
    else:r=exterior_w4(z,a.cap,detail=a.boxes,tail=a.tail,split=a.split)
    print(json.dumps(dict(scope=KEY,role=a.role,raw_floor=len(str(int(z[2])))-1,**r),sort_keys=True))

if __name__=='__main__':main()
