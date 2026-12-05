"""Bounded exact certificates for residual h6 Φ19 emitter boxes."""
import argparse,gzip,json,sys
from pathlib import Path
from math import gcd,comb
from subprocess import run as child
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6InteriorDirect import digest
from math import log
from SmallDivisorPoly import divided_poly_certificate
from H6SquareRoles import KEY,context,exterior

RAW=HERE/'H6ExteriorBoxes.discovery.json'
CERT=HERE/'H6ExteriorPolys.json.gz'


def side_bands(w,side):
    e,v,r,lo,hi,Z,M,L,U,C,V,N,K=w
    assert e in (2,4) and 0<lo<=L<=U<=hi and L%M==U%M==r and gcd(Z,M)==1
    assert 0<C<=V and C%M==V%M==Z*pow(r,-1,M)%M
    assert N==1+(U-L)//M and K==1+(V-C)//M
    assert side in (0,1)
    low,high=((L,U),(C,V))[side];g=low
    while g<=high:
        X=(min(high,1000*g-1)-g)//M
        yield g,X
        g+=(X+1)*M


def guess(g,X,Z):
    x,z,b=log(X),log(Z),log(g)
    opts=[(m*b-(z*m*(m+1)/(2*d)+x*(d-1)/2+(d-1)*log(2)/4+log(d)/2),-d,m,d)
          for m in range(1,4) for d in range(m+1,9)]
    good=[p for p in opts if p[0]>8]
    return min(good,key=lambda p:(p[3],p[2],-p[0])) if good else max(opts)


def best(w):
    def sides():
        for side in (0,1):
            yield side,[(g,X,guess(g,X,w[5]) if X else (1.,0,0,0)) for g,X in side_bands(w,side)]
    return max(sides(),key=lambda s:(min(q[2][0] for q in s[1]),-len(s[1])))


def check(wide,p):
    assert __debug__ and p['sha']==digest(wide) and len(p['classes'])==len(wide)
    verified=0;pending=[];roots=0
    for i,(w,c) in enumerate(zip(wide,p['classes'])):
        ss=list(side_bands(w,c[0]));assert len(c[1])==len(ss)
        Z,M=w[5:7]
        for j,((g,X),r) in enumerate(zip(ss,c[1])):
            if not X:assert r is None;found=[0]
            elif r is None:pending.append([i,j]);continue
            else:found=divided_poly_certificate(r[1],r[0],Z,g,M,X)
            roots+=len(found)
            if any(Z%(g+M*x)==0 for x in found):pending.append([i,j])
            else:verified+=1
    return dict(boxes=len(wide),verified=verified,pending=pending,roots=roots,closed_exterior=not pending)


def discover(wide,command,cap,*,dest=CERT):
    p=dict(sha=digest(wide),classes=[]);lines=[];keys=[]
    for i,w in enumerate(wide):
        side,ss=best(w);p['classes'].append([side,[None]*len(ss)])
        Z,M=w[5:7];inv=pow(M,-1,Z)
        for j,(g,X,(margin,_,m,d)) in enumerate(ss):
            if not X or margin<0 or len(keys)>=cap:continue
            a=g*inv%Z
            mat=[[0]*d for _ in range(d)]
            for k in range(d):
                h=min(k,m);s=k-h
                for l in range(h+1):mat[l+s][k]=comb(h,l)*a**(h-l)*Z**(m-h)*X**(l+s)
            B='['+';'.join(','.join(map(str,row)) for row in mat)+']'
            lines.append(f'B={B};R=B*qflll(B);print(vector({d},j,vector({d},k,R[k,j])));')
            keys.append((i,j,g,X,m,d))
    assert keys
    out=child(command,input='\n'.join(lines)+'\n',text=True,stdout=-1,check=True,timeout=120).stdout.splitlines()
    assert len(out)==len(keys)
    for (i,j,g,X,m,d),line in zip(keys,out):
        power=[X**i for i in range(d)];opts=[]
        for col in json.loads(line):
            if sum(map(abs,col))>=g**m:continue
            assert all(v%q==0 for v,q in zip(col,power))
            f=[v//q for v,q in zip(col,power)]
            while f and not f[-1]:f.pop()
            opts.append((sum(map(abs,col)),f))
        if opts:p['classes'][i][1][j]=[m,min(opts)[1]]
    z=check(wide,p);dest.write_bytes(gzip.compress((json.dumps(p,separators=(',',':'))+'\n').encode(),compresslevel=9,mtime=0));return z

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=('stats','discover','check'));ap.add_argument('--bands',type=int,default=2000);a=ap.parse_args()
    if a.mode!='check':
        s=json.loads(RAW.read_text(encoding='utf-8-sig'))['scan'];wide=s['wide'];assert not any(s[k] for k in ('guarded','hit_guard','divisors')) and len(wide)==s['oversize']==190
    if a.mode=='stats':
        bs=[best(w)[1] for w in wide];margins=[p[2][0] for b in bs for p in b if p[1]]
        z=dict(boxes=len(wide),bands=sum(map(len,bs)),possible=sum(x>=0 for x in margins),min_margin=min(margins),max_margin=max(margins),all_possible=sum(all(x[2][0]>=0 for x in b) for b in bs))
    elif a.mode=='discover':
        gp='Research/P19I00009/Continuation/C/.discovery/tools/usr';cmd=['wsl','-e','env',f'LD_LIBRARY_PATH={gp}/lib/x86_64-linux-gnu',f'{gp}/bin/gp','-fq','-s','128M']
        assert 1<=a.bands<=3000;z=discover(wide,cmd,a.bands)
    else:
        x=exterior(*context(True),3000000,only=(1,),details=True)['sources'][0]
        assert x['source']==1 and not any(x['scan'][k] for k in ('guarded','hit_guard','divisors'))
        wide=x['scan']['wide'];assert len(wide)==x['scan']['oversize']==190
        z=check(wide,json.loads(gzip.decompress(CERT.read_bytes())))
        assert z==dict(boxes=190,verified=2020,pending=[],roots=0,closed_exterior=True)
    print(json.dumps(dict(scope=KEY,role='Phi_19_of_T_exterior_emitter',**z),sort_keys=True))
