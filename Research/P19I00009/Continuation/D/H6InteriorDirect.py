"""Cold exact direct-side small-divisor certificate for h6 square Euler interiors."""
import argparse,hashlib,json,sys
from math import comb, gcd, log
from pathlib import Path
from subprocess import run as child
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6SquareRoles import KEY,context,interior
from SmallDivisorPoly import divided_poly_certificate

CERT=HERE/'H6InteriorDirectPolys.json'
BOXES=HERE/'H6InteriorBoxes.discovery.json'


def direct(w,ratio=1000):
    _,v,r,lo,hi,Z,M,L,U,C,V,N,K=w
    assert 0<lo<=L<=U<=hi and L%M==U%M==r and gcd(Z,M)==1
    assert 0<C<=V and C%M==V%M==Z*pow(r,-1,M)%M
    assert N==1+(U-L)//M and K==1+(V-C)//M
    g=L
    while g<=U:
        X=(min(U,ratio*g-1)-g)//M
        yield g,X
        g+=(X+1)*M


def digest(w):return hashlib.sha256(json.dumps(w,separators=(',',':')).encode()).hexdigest()


def check(wide,package):
    assert __debug__ and package['sha']==digest(wide) and len(package['certs'])==len(wide)
    n=ok=roots=0;pending=[]
    for i,(w,cs) in enumerate(zip(wide,package['certs'])):
        _,v,r,lo,hi,Z,M,*_=w
        ss=list(direct(w));assert len(cs)==len(ss)
        for j,((g,X),c) in enumerate(zip(ss,cs)):
            n+=1
            if not X:assert c is None;found=[0]
            elif c is None:pending.append((i,j,'missing certificate'));continue
            else:
                assert c[0]==1 and 3<=len(c[1])<=4
                found=divided_poly_certificate(c[1],c[0],Z,g,M,X)
            if any(Z%(g+M*x)==0 for x in found):pending.append((i,j,'possible divisor'))
            else:ok+=1
            roots+=len(found)
    return dict(bands=n,certified=ok,possible_integer_roots=roots,pending=pending)


def guess(g,X,Z):
    x,z,b=log(X),log(Z),log(g)
    opts=[(m*b-(z*m*(m+1)/(2*d)+x*(d-1)/2+(d-1)*log(2)/4+log(d)/2),-d,m,d)
          for m in range(1,4) for d in range(m+1,9)]
    good=[p for p in opts if p[0]>8]
    return min(good,key=lambda p:(p[3],p[2],-p[0])) if good else max(opts)


def discover(wide,command):
    packs=[[None]*len(list(direct(w))) for w in wide];messages=[];keys=[]
    for i,w in enumerate(wide):
        Z,M=w[5:7]
        inverse=pow(M,-1,Z)
        for j,(g,X) in enumerate(direct(w)):
            if not X:continue
            _,_,m,d=guess(g,X,Z)
            a=g*inverse%Z
            # Rows hold coefficients across input columns. f(x) belongs
            # to (Z,x+a)^m; all arithmetic still must pass cold checks.
            mat=[[0]*d for _ in range(d)]
            for k in range(d):
                h=min(k,m);s=k-h
                for l in range(h+1):mat[l+s][k]=comb(h,l)*a**(h-l)*Z**(m-h)*X**(l+s)
            B='['+';'.join(','.join(map(str,row)) for row in mat)+']'
            messages.append(f'B={B};R=B*qflll(B);print(vector({d},j,vector({d},k,R[k,j])));')
            keys.append((i,j,g,X,m,d,Z,M))
    assert 0<len(keys)<=1000
    raw=child(command,input='\n'.join(messages)+'\n',text=True,stdout=-1,check=True,timeout=120).stdout.splitlines()
    assert len(raw)==len(keys)
    for (i,j,g,X,m,d,Z,M),line in zip(keys,raw):
        opts=[]
        power=[X**i for i in range(d)]
        for col in json.loads(line):
            if sum(map(abs,col))>=g**m:continue
            assert all(v%q==0 for v,q in zip(col,power))
            f=[v//q for v,q in zip(col,power)]
            while f and not f[-1]:f.pop()
            opts.append((sum(map(abs,col)),f))
        if opts:packs[i][j]=[m,min(opts)[1]]
    p=dict(sha=digest(wide),certs=packs)
    result=check(wide,p)
    CERT.write_text(json.dumps(p,separators=(',',':'))+'\n',encoding='utf-8')
    return result

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--discover',action='store_true');p=a.parse_args()
    if p.discover:
        w=json.loads(BOXES.read_text(encoding='utf-8-sig'))['boxes']
        gp='Research/P19I00009/Continuation/C/.discovery/tools/usr';cmd=['wsl','-e','env',f'LD_LIBRARY_PATH={gp}/lib/x86_64-linux-gnu',f'{gp}/bin/gp','-fq','-s','128M']
        result=discover(w,cmd)
    else:
        z=context(True);o=interior(*z,50000,boxes=True)
        assert [d for d,_,_ in z[-1]]==[19,3] and o['by_block']=={19:42,3:0} and o['tested']==70348
        result=check(o['boxes'],json.loads(CERT.read_bytes()))
    if not p.discover:assert result==dict(bands=230,certified=230,possible_integer_roots=0,pending=[])
    print(json.dumps(dict(scope=KEY,role='interior_unnamed_linear_euler',**result,closed_interior=not result['pending']),sort_keys=True))
