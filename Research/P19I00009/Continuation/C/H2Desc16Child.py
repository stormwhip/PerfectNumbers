"""Cold tertiary h2 exact axis inside primary e16, mandatory-descendant e2."""
from argparse import ArgumentParser
from math import prod
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,Axis,Multi,H18Linear as L
from Scope import SIG,O,T,S,factors
from DoubleSupport import support

R=262340361175795769801626863683536500324295531723809901
F={1:(2,2089,3329,16111,373343),2:(3,13,100801),4:(5,11,31,191),5:(2,3,7,13,2089,3329,16111,100801,373343),6:(29,),8:(3,13,19,100801)}


def nested(k,rows,hints,ts,s):
    p,q=D.A.P,D.Q[16];h=2;assert k==[18,h,p,16,q,2] and R in hints
    auth=Axis.prime
    assert auth(R) and SIG(q,2)%R==0 and all(auth(t) and SIG(R,e)%t==0 for e,z in F.items() for t in z)
    es,tail=Axis.axis(h,R,((p,16),(q,2)),auth=auth);cuts=[]
    for e in es:
        rs=rows|{R:e};out=prod(SIG(a,b) for a,b in rs.items());key=k+[R,e];known=set(hints)|set(factors(h))|set(O.primes(3000))|{a for j,v in F.items() if (e+1)%(j+1)==0 for a in v}
        known=tuple(sorted(a for a in known if a!=2 and a not in rs and out%a==0));sp=support(rs,known,auth)
        t=Axis.exact(h,((p,16),(q,2),(R,e)),known,banned=sp['absent_bases']);assert t['scope']==key
        closed=t['closed'] or sp['abundant'];b=None
        if not closed and e%2==0 and {'other','exterior_named'}<=set(t.get('strict_roles',())):
            b=L.examine(key,rs,known,(*ts,q),sp);closed=b['closed_interior'] and b['closed_exterior']
        cuts.append(dict(scope=key,support=sp,two_target=t,linear=b,closed=closed))
    done=sorted(t['scope'][-1] for t in cuts if t['closed']);rem=sorted(set(es)-set(done))
    return dict(scope=k,owner=R,axis=es,tail=tail,cuts=cuts,exact_heights_excluded=done,remaining=rem,closed=not rem)


def run():
    assert __debug__
    return D.run(16,heights=(2,),inspect=nested)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H2Desc16ChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
