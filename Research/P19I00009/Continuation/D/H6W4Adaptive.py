"""Interval bands for W4, small-divisor proofs independently cold-checked."""
from math import comb,gcd,log
import sys
from subprocess import run as child
import gzip,json
from H6InteriorDirect import digest
from SmallDivisorPoly import divided_poly_certificate,_mod_zero


def endpoints(w,side):
    e,v,r,lo,hi,Z,M,L,U,C,V,N,K=w
    assert e in (2,4) and 0<lo<=L<=U<=hi and L%M==U%M==r and gcd(Z,M)==1
    assert 0<C<=V and C%M==V%M==Z*pow(r,-1,M)%M
    assert N==1+(U-L)//M and K==1+(V-C)//M
    assert side in (0,1)
    return ((L,U),(C,V))[side]


def sketch(w,side):
    Z,M=w[5:7];g,h=endpoints(w,side);b=log(Z);plan=[]
    # Exponentiate only the bound on r=X, not real-valued endpoints. The
    # chosen width need not be exact: discovery's proof can be rejected.
    opts=[(m,d,b*m*(m+1)/(2*d)+(d-1)*log(2)/4+log(d)/2) for m in range(1,5) for d in range(m+1,min(2*m+5,13))]
    while g<=h:
        sz=(h-g)//M;c=log(g);res=[]
        if not sz:
            plan.append((g,0,1,2));break
        logsz=log(sz)
        for m,d,base in opts:
            ex=(m*c-base-20)*2/(d-1)
            if ex<=0:continue
            if ex>logsz:rr=sz
            else:
                k=int(ex/log(2));rr=min(sz,1<<k)
            res.append((d,m,rr))
        if not res:return None
        d,m,X=max(res,key=lambda r:(r[2],-r[0],-r[1]))
        plan.append((g,X,m,d));g+=(X+1)*M
        if len(plan)>2048:return None
    return plan


def plan(wide):
    out=[]
    for i,w in enumerate(wide):
        q=[(a,s) for a in (0,1) if (s:=sketch(w,a)) is not None]
        assert q,(i,'no complete adaptive side')
        out.append(min(q,key=lambda a:(len(a[1]),sum(d for _,_,_,d in a[1]))))
    return out


def check(wide,p):
    assert __debug__ and p['sha']==digest(wide) and len(p['classes'])==len(wide)
    verified=roots=0;pending=[]
    for i,(w,(side,proofs)) in enumerate(zip(wide,p['classes'])):
        Z,M=w[5:7];g,h=endpoints(w,side);assert 1<=len(proofs)<=2048
        for j,(X,c) in enumerate(proofs):
            assert type(X) is int and 0<=X<=(h-g)//M
            if not X:
                assert c is None;found=[0]
            elif c is None:
                pending.append([i,j]);g+=(X+1)*M;continue
            else:found=divided_poly_certificate(c[1],c[0],Z,g,M,X,residue_screen=True)
            roots+=len(found)
            if any(Z%(g+M*y)==0 for y in found):pending.append([i,j])
            else:verified+=1
            g+=(X+1)*M
        assert g==h+M
    return dict(boxes=len(wide),verified=verified,pending=pending,roots=roots,closed_role=not pending)


def discover(wide,command,dest,*,batch=160):
    ps=plan(wide);p=dict(sha=digest(wide),classes=[[a,[[X,None] for g,X,m,d in s]] for a,s in ps]);lines=[];keys=[]
    def drain():
        out=child(command,input='\n'.join(lines)+'\n',text=True,stdout=-1,check=True,timeout=240).stdout.splitlines()
        assert len(out)==len(keys)
        for (i,j,g,X,m,d),line in zip(keys,out):
            lim=g**m;power=[X**i for i in range(d)];opt=[]
            for col in json.loads(line):
                norm=sum(map(abs,col))
                if norm>=lim:continue
                assert all(v%q==0 for v,q in zip(col,power));a=[v//q for v,q in zip(col,power)]
                while a and not a[-1]:a.pop()
                opt.append((norm,a))
            if opt:
                good=[]
                for norm,a in opt:
                    for prime in (2,3,5,7,11,13,17,19,23,29,31):
                        aa=[v%prime for v in a]
                        if not any(_mod_zero(aa,r,prime) for r in range(prime)):
                            good.append((norm,a));break
                p['classes'][i][1][j][1]=[m,min(good or opt)[1]]
        lines.clear();keys.clear()
    for i,(w,(_side,sp)) in enumerate(zip(wide,ps)):
        Z,M=w[5:7];inv=pow(M,-1,Z)
        for j,(g,X,m,d) in enumerate(sp):
            if not X:continue
            a=g*inv%Z
            mat=[[0]*d for _ in range(d)]
            for k in range(d):
                h=min(k,m);s=k-h
                for l in range(h+1):mat[l+s][k]=comb(h,l)*a**(h-l)*Z**(m-h)*X**(l+s)
            B='['+';'.join(','.join(map(str,row)) for row in mat)+']'
            lines.append(f'B={B};R=B*qflll(B);print(vector({d},j,vector({d},k,R[k,j])));');keys.append((i,j,g,X,m,d))
            if len(lines)>=batch:drain()
        if i%50==49:print(f'{i+1}/{len(wide)}',file=sys.stderr,flush=True)
    if lines:drain()
    # Artifact is only a discovery result until complete cold `check`.
    dest.write_bytes(gzip.compress((json.dumps(p,separators=(',',':'))+'\n').encode(),compresslevel=9,mtime=0))
    return check(wide,p)
