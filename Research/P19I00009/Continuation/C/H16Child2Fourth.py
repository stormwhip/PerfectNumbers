"""Cold h16 R²/38011^2,^4,^6 nested fourth-owner exact axes (partial)."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2 as A,H16Post as P,Axis,H18Linear as L
from Scope import T,S,O,scope,prime,SIG,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={2:1321,4:417521267531399221,6:25363224396343}
F={2:{1:(2,661),2:(3,37,15733),4:(5,211,6091,474241),6:(29,16451,11146935594313),8:(3,3,37,307,15733,5769753717893923),10:(11,727,2782187,727852955000116849949),12:(53,495899,1075210744645528051967125715659),16:(137,2556515595611,40617308838551387,6049142418665334193),18:(457,9311,35291252893454428462097409153500725313596129277357)},
   4:{2:(3,571,3716078443717,27385140194279736403),8:(3,3,571,3716078443717,27385140194279736403,919,1921475484037109461720538789675942417945284727219970243541814522574984762028326131737930860626700521419)},
   6:{2:(3,10729,135543229,147451977266791),4:(11,37620552647826897104675068472945615716061849082391891),6:(7,883163,19869823,2587473870986693207,6261658271824519747,133760703595286974137938448919),10:(23,2308971611,33809852767270999,371595164537781209749824704755285243625099,165114372256456895320418406778935623728107931604632903473147824881)}}
DOM={2:([1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36,37,38,40,41,42,44,45,46,48,49,50,52,53,54,56,57,58,60,61,62,64,65,66,68,69,70,72,73,74,76,77,78,80,81,82,84,85,86,88,89,90,92,93,94,96,97,98,100,101,102,104,105,106,108,109],219),
     4:([1,2,4,5,6,8,9,10,12,13,14,16,17,18],39),6:(list(range(2,25,2)),49)}


def run(v,*,carrier=None,interior=None,details=False,high=False):
    assert __debug__ and v in Q and (interior is None or carrier is None) and (not high or v==2)
    name='H16Child2Fourth2Primes.json' if v==2 else 'H16Child2FourthPrimes.json'
    data=json.loads((HERE/name).read_bytes());extra={}
    if high:
        d=json.loads((HERE/'H16Child2Fourth2High.json').read_bytes());data.update(d['ecpp']);extra={int(e):fs for e,fs in d['factors'].items()}
    reg=PrimeRegistry(data);auth=lambda q:prime(q) or reg(q)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=P.A.H,P.A.P,P.A.R;t=A.Q;q=Q[v];x=((p,2),(r,2),(t,v));k=[18,h,p,2,r,2,t,v]
        assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0 and auth(t) and SIG(r,2)%t==0
        assert SIG(t,v)==prod(A.F[v]) and q in A.F[v] and all(auth(j) for j in A.F[v])
        assert all(SIG(q,e)==prod(fs) and all(auth(j) for j in fs) for e,fs in F[v].items())
        assert all(auth(j) and SIG(q,e)%j==0 for e,fs in extra.items() for j in fs)
        _,_,_,base,_=P.context(2,auth);es,tail=Axis.axis(h,q,x,auth=auth)
        if v in DOM:assert (es,tail)==DOM[v]
        out=[];z0=carrier if carrier is not None else interior
        for e in (es if z0 is None else (z0,)):
            assert e in es
            rows=scope(h)|dict(x)|{q:e};o=prod(SIG(j,d) for j,d in rows.items());key=k+[q,e]
            known=set(base)|set(A.F[v])|set(O.primes(3000))|{j for d,fs in (*F[v].items(),*extra.items()) if (e+1)%(d+1)==0 for j in fs}
            f=tuple(sorted(j for j in known if j not in rows and o%j==0));s=support(rows,f,auth);a=key,rows,f,(T,S,p),s
            if carrier is not None:return scan_carrier(*a,details=details)
            if interior is not None:
                from H16PostTen import interior as boxes
                return dict(scope=key,boxes=boxes(rows,f,s,(T,S,p)))
            w=Axis.exact(h,x+((q,e),),f,banned=s['absent_bases']);assert w['scope']==key
            b=None;closed=w['closed'] or s['abundant']
            if not closed and {'other','exterior_named'}<=set(w.get('strict_roles',())):
                b=L.examine(*a);assert b['scope']==key;closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=w,linear=b,closed=closed))
        return dict(scope=k,owner=str(q),axis=es,tail=tail,cuts=out,remaining=[w['scope'][-1] for w in out if not w['closed']])
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('--carrier',type=int);ap.add_argument('--interior',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--high',action='store_true');a=ap.parse_args()
    print(json.dumps(run(a.v,carrier=a.carrier,interior=a.interior,details=a.details,high=a.high),indent=2))
