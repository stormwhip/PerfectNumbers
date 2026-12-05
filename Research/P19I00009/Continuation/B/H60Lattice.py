"""Cross-check remaining h60 compulsory Φ13 carrier windows by exact quadratic certificates."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Tertiary60 import Carrier,verify,initial,C,ACCEPTED
from Tertiary60Carrier import CUTS,AFTER
from Part60Tight import AFTER as SECONDARY
from Mid import P,Q
from math import gcd,isqrt


def roots(c,b,k):
    if not k:return [-c//b] if b and c%b==0 else []
    d=b*b-4*k*c
    if d<0:return []
    s=isqrt(d)
    if s*s!=d:return []
    return sorted({x//(2*k) for x in (-b-s,-b+s) if x%(2*k)==0})


def bands(w):
    # Same generic quadratic certificate as C/H14Lattice, without its
    # case-specific imports (B and C have incompatible `Scope` modules).
    e,_,r,lo,hi,Z,m,L,U,C,V,N,K=w
    assert e==2 and 0<lo<=L<=U<=hi and 0<C<=V and gcd(Z,m)==gcd(r,m)==1
    assert L%m==U%m==r and C%m==V%m==Z*pow(r,-1,m)%m
    assert N==1+(U-L)//m and K==1+(V-C)//m
    s=isqrt(Z);s+=s*s<Z
    for side,(l,u) in enumerate(((L,U),(C,V))):
        g=l+max(0,(s-l+m-1)//m)*m
        while g<=u:
            X=(min(u,1000*g-1)-g)//m
            assert X>=0
            yield side,g,X,g*pow(m,-1,Z)%Z
            g+=(X+1)*m


def digest(wide):return sha256(json.dumps(wide,separators=(',',':')).encode()).hexdigest()


def certify(wide,package):
    assert __debug__ and package['wide_sha256']==digest(wide) and len(package['classes'])==len(wide)
    counts=dict(bands=0,polynomials=0,trivial=0,root_candidates=0,divisors=0);left=[]
    for i,(w,certs) in enumerate(zip(wide,package['classes'])):
        _,_,r,lo,hi,Z,m,L,U,C,V,N,K=w
        bs=list(bands(w));assert len(certs)==len(bs)
        for j,((side,g,X,a),f) in enumerate(zip(bs,certs)):
            counts['bands']+=1
            if X==0:
                assert f is None
                ys=[0];counts['trivial']+=1
            elif f is None:
                left.append([i,j,'missing polynomial']);continue
            else:
                assert len(f)==3 and any(f) and all(type(z) is int for z in f)
                c,b,k=f
                assert (c-b*a+k*a*a)%Z==0 and abs(c)+abs(b)*X+abs(k)*X*X<g
                ys=roots(c,b,k);counts['polynomials']+=1
            for y in ys:
                if not 0<=y<=X:continue
                counts['root_candidates']+=1
                fct=g+m*y
                if Z%fct:continue
                q=fct if side==0 else Z//fct
                if lo<=q<=hi and q%m==r:
                    counts['divisors']+=1;left.append([i,j,'divisor',q])
    return dict(wide_classes=len(wide),wide_sha256=digest(wide),checked=counts,remaining=left)


def discover(b,c):
    saved=Carrier.carrier;wide=[]
    def wrapper(data,j,col,**kw):
        z=saved(data,j,col,**kw)
        assert z['complete'] and len(z['remaining'])==z['open']
        if z['open']:
            s,d,Z=data['blocks'][j]
            assert j==0 and d==13 and s==data['ts'][0]
            for ids,e,lo,hi,cl,ch,m in z['remaining']:
                wide.append([e,list(ids),lo%m,lo,hi,Z,m,lo,hi,cl,ch,(hi-lo)//m+1,(ch-cl)//m+1])
        return z
    Carrier.carrier=wrapper
    try:z=verify(b,c,'carrier')
    finally:Carrier.carrier=saved
    assert len(wide)==18 and not z['free'] and not z['named'] and not z['interior'] and not z['closed']
    return z,wide


def make(wide):
    from PartialDivisor import lll
    classes=[]
    for w in wide:
        Z=w[5];cs=[]
        for _,g,X,a in bands(w):
            if X==0:cs.append(None);continue
            rows=lll([[Z,0,0],[a,X,0],[0,a*X,X*X]])
            z=min(rows,key=lambda v:sum(map(abs,v)))
            cs.append([z[0],z[1]//X,z[2]//(X*X)] if sum(map(abs,z))<g else None)
        classes.append(cs)
    return dict(wide_sha256=sha256(json.dumps(wide,separators=(',',':')).encode()).hexdigest(),classes=classes)


def main():
    p=ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--discover',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    f=HERE/'H60LatticePolys.json';known={} if a.discover else json.loads(f.read_bytes())
    qheight=8; hleft=tuple(AFTER[qheight]);assert hleft==(2,6)
    for c in hleft:
        z,w=discover(qheight,c)
        if a.discover:
            print(json.dumps(dict(stage='windows',scope=z['scope'],count=len(w),bands=sum(len(list(bands(x))) for x in w))),flush=True)
            known[str(c)]=make(w)
        out=certify(w,known[str(c)]);print(json.dumps(dict(scope=z['scope'],**out),sort_keys=True),flush=True)
        if a.check:assert not out['remaining']
    if a.discover:f.write_text(json.dumps(known,separators=(',',':'))+'\n',encoding='ascii')
    if a.check:
        _,_,q,spec=initial(qheight);assert q==C[qheight]
        parts=[set(ACCEPTED[qheight]),set(CUTS[qheight]),set(hleft)]
        assert sum(map(len,parts))==len(spec) and set().union(*parts)==set(spec)
        rest=sorted(set(SECONDARY)-{qheight});assert rest==[2,4]
        print(json.dumps(dict(scope=[12,60,P,2,Q[2],qheight],closed=True,whole_h60_closed=False,
                              tertiary_owner=q,tertiary_covered=spec,tertiary_lattice=list(hleft),
                              secondary_remaining=rest,prior_required=['Tertiary60.py --accepted','Tertiary60Carrier.py --check']),sort_keys=True),flush=True)


if __name__=='__main__': main()
