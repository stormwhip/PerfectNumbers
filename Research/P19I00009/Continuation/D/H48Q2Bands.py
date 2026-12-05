"""Verify exact carrier bands for the last h48 R4/fourth-square/fifth-square leaf."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from math import comb,gcd,log
import gzip,json,os,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H48Q2Price import bound,descendant
# The generic verifier uses only stdlib and exact integers. The reducer below is
# invoked only for discovery, and none of its output bypasses the cold checks.
from SmallDivisorPoly import divided_poly_certificate,_mod_zero

BANK=HERE/'H48Q2Polys.json.gz'
BANK_SHA='1737fa4cb39576610129cf10d69f70af0d680a689e8a81bf825e07547eb63b5d'
KEY=[12,48,854308671269,2,40043070799,2,3531409562053,4,5139030800958085467391,2,18582299755204921664728544255772871,2]


def windows():
    r,hs,p,s,(_,ax)=descendant(4);assert 2 in ax
    win=[];z=bound({**r,p:2},hs,p,[*s,p,2],'r',350000,win)
    assert z['scope']==KEY and not z['closed'] and z['floor']==2553 and not any(z[a] for a in ('free','named','interior'))
    assert z['pairs']==[248279,77580,8610] and len(win)==24
    assert [k[:2] for k in z['scans']]==[(True,24),(True,0),(True,0)]
    assert all(e==2 for e,*_ in win)
    return z,win


def digest(w):return sha256(json.dumps(w,separators=(',',':')).encode()).hexdigest()


def endpoints(w,side):
    e,_,r,lo,hi,Z,M,L,U,C,V,N,K=w
    assert e in (2,4) and 0<lo<=L<=U<=hi and 0<C<=V and gcd(Z,M)==gcd(r,M)==1
    assert L%M==U%M==r and C%M==V%M==Z*pow(r,-1,M)%M
    assert N==1+(U-L)//M and K==1+(V-C)//M and side in (0,1)
    return ((L,U),(C,V))[side]


def sketch(w,side):
    Z,M=w[5:7];g,h=endpoints(w,side);b=log(Z);items=[]
    opts=[(m,d,b*m*(m+1)/(2*d)+(d-1)*log(2)/4+log(d)/2) for m in range(1,5) for d in range(m+1,min(2*m+5,13))]
    while g<=h:
        sz=(h-g)//M
        if not sz:items.append((g,0,1,2));break
        c=log(g);opts1=[]
        for m,d,base in opts:
            ex=(m*c-base-20)*2/(d-1)
            if ex>0:opts1.append((min(sz,1<<int(ex/log(2))) if ex<log(sz) else sz,m,d))
        if not opts1 or len(items)>=2047:return None
        X,m,d=max(opts1,key=lambda v:(v[0],-v[2],-v[1]));items.append((g,X,m,d));g+=(X+1)*M
    return items


def plan(win):
    for w in win:
        choices=[(s,a) for s in (0,1) if (a:=sketch(w,s)) is not None]
        assert choices
        yield min(choices,key=lambda v:(len(v[1]),sum(x[3] for x in v[1])))


def check(win,bank):
    assert __debug__ and bank['sha']==digest(win)
    verified=roots=0;pending=[]
    for i,(w,(side,bands)) in enumerate(zip(win,bank['classes'],strict=True)):
        Z,M=w[5:7];g,h=endpoints(w,side);assert 1<=len(bands)<=2048
        for j,(X,entry) in enumerate(bands):
            assert type(X) is int and 0<=X<=(h-g)//M
            if X:
                power,poly=entry;rr=divided_poly_certificate(poly,power,Z,g,M,X,residue_screen=True)
            else:
                assert entry is None;rr=[0]
            roots+=len(rr)
            if any(Z%(g+M*y)==0 for y in rr):pending.append([i,j])
            else:verified+=1
            g+=(X+1)*M
        assert g==h+M
    return dict(boxes=len(win),verified=verified,pending=pending,roots=roots,closed_role=not pending)


def discover(win):
    from flint import fmpz_mat
    entries=[]
    for w,(side,bands) in zip(win,plan(win),strict=True):
        Z,M=w[5:7];u=pow(M,-1,Z);out=[]
        for g,X,m,d in bands:
            if not X:out.append([X,None]);continue
            a=g*u%Z
            mat=[[0]*d for _ in range(d)]
            for k in range(d):
                h=min(k,m);s=k-h
                for l in range(h+1):mat[k][l+s]=comb(h,l)*a**(h-l)*Z**(m-h)*X**(l+s)
            reduced=fmpz_mat(mat).lll(); candidates=[]
            for i in range(d):
                b=[int(reduced[i,j]) for j in range(d)];norm=sum(map(abs,b))
                if norm>=g**m:continue
                assert all(c%X**j==0 for j,c in enumerate(b))
                f=[c//X**j for j,c in enumerate(b)]
                while not f[-1]:f.pop()
                mod=any(not any(_mod_zero(f,t,q) for t in range(q)) for q in (2,3,5,7,11,13,17,19,23,29,31))
                candidates.append((not mod,norm,f))
            assert candidates
            out.append([X,[m,min(candidates)[-1]]])
        entries.append([side,out])
    return dict(sha=digest(win),classes=entries)


def verify():
    raw=BANK.read_bytes();assert sha256(raw).hexdigest()==BANK_SHA
    z,w=windows();q=check(w,json.loads(gzip.decompress(raw)))
    assert q==dict(boxes=24,verified=48,pending=[],roots=0,closed_role=True)
    return dict(z,polynomials=q,bank_sha256=BANK_SHA,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--discover',action='store_true');a=ap.parse_args()
    if a.discover:
        sys.path.insert(0,str(Path(os.environ['TEMP'])/'pnc-flint'))
        _,w=windows();bank=discover(w);q=check(w,bank);assert q['closed_role'] and q['roots']==0
        BANK.write_bytes(gzip.compress((json.dumps(bank,separators=(',',':'))+'\n').encode(),compresslevel=9,mtime=0));print(json.dumps(q,sort_keys=True))
    else:print(json.dumps(verify(),sort_keys=True))
