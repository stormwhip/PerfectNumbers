"""Independent two-pass integer cut for new 7:486 cells; PR19 cert verifier for ECPP only.
Continuous multiplier floor followed by exact integer exponent ceilings in each t-slice.
"""
from collections import defaultdict
from pathlib import Path
from functools import cache
from math import prod,gcd
import gzip,json,sys
R=Path(__file__).resolve().parents[2];C=R/'Conserved2400/C';sys.path.insert(0,str(R/'UnifiedEvening2400/TwoPivots'));from Verify import loadbook
p,s,t=7,349667,1229048719;B=10**2400;U=5336836487629459
@cache
def sig(q,a):return (q**(a+1)-1)//(q-1)
def val(x,q):
    j=0
    while x%q==0:j+=1;x//=q
    return j

def strip(x,pool):
    while (d:=gcd(x,pool))>1:x//=d
    return x
@cache
def phi(z,f):
    ds={1:z-1}
    for d in range(2,f+2):
        if (f+1)%d==0:ds[d]=(z**d-1)//prod(v for e,v in ds.items() if d%e==0)
    assert prod(ds.values())==z**(f+1)-1
    return [(d,n) for d,n in ds.items() if d!=1]
@cache
def maxlevel(z,p):
    # any compatible row under B has exponent+1 < 5100; valuation uses actual order plus length shift.
    for n in range(1,5100,2):
        if (p-1)%n==0 and pow(z,n,p)==1:
            b=0 if n==1 else val(z**n-1,p);w=n
            while w*p<5100:b+=1;w*=p
            return b
    return 0

def run(cell,rich=False,quota=None,extra=(),profile=False,via=None):
    i,j=map(int,cell.split(','));rows={p:486,s:i,t:j,**dict(extra)};X=prod(q**f for q,f in rows.items());S=prod(sig(q,f) for q,f in rows.items());cp=486-val(S,p);ct=j-val(S,t);T=s**(i-1);assert val(S,s)==1
    book=json.load(gzip.open(R/'JointFrontier2400/Agents/B/Hints7.json.gz'));_,oldcert=loadbook({'ecpp':book['ecpp']});edges=list(map(tuple,book['edges']));vs=set(book['verts'])|set(json.loads((C/'Trial.json').read_bytes()))|set(json.loads((C/'Seeds.json').read_bytes()));pok={}
    if rich:
        more=json.loads((C/'More.json').read_bytes());edges=sorted(set(edges)|set(map(tuple,more['edges'])));vs.update(more['verts']);pok=more['pock']
    if rich in ('layer','plus'):
        layer=list(map(tuple,json.loads((C/'Layer.json').read_bytes())));vs.update(a for a,b in layer);edges=sorted(set(edges)|set(layer))
    if rich=='plus':
        from NormPrime import prove,big,z as parent
        assert prove() and sig(parent,4)==45751*big;vs.add(big);edges=sorted(set(edges)|{(big,parent)})
    @cache
    def cert(z):
        if rich=='plus' and z==big:return True
        if str(z) not in pok:return oldcert(z)
        fs=pok[str(z)];assert len({q for q,e,g in fs})==len(fs) and all(q<z and e>0 and (q==2 or cert(q)) and pow(g,z-1,z)==1 and gcd(pow(g,(z-1)//q,z)-1,z)==1 for q,e,g in fs);a=prod(q**e for q,e,g in fs);return (z-1)%a==0 and a*a>z
    if via:
        # Phase 2 graph/primality backend shared (not price/abundance/CRT).
        sys.path.insert(0,str(C/'Phase2'));from ECGraph import ecgraph
        vlist,edges,cert=ecgraph(via=='ecplus');vs=set(vlist)
    D=strip(S,prod(rows));vs-=set(rows)|{19};roots=sorted(q for q in vs if D%q==0);children=defaultdict(list);chart=defaultdict(list)
    for a,b in edges:
        if a in vs and b in vs:chart[b].append(a)
    nodes=roots[:];seen=set(nodes)
    for z in nodes:
        assert cert(z) and (z%4!=1 or (z+1)%T)
        for q in chart[z]:
            if q not in seen:seen.add(q);nodes.append(q);children[z].append(q)
    pool=prod(seen)*prod(rows)
    minima={r:val(D,r)+(val(D,r)%2) for r in roots};anum=S*prod(sig(r,h) for r,h in minima.items());aden=X*prod(r**h for r,h in minima.items())
    if via and anum>2*aden:print(cell,'compulsory abundance',flush=True);return
    @cache
    def abok(z,h,y):
        n=anum*y;d=aden*z**h
        if z in minima:n*=z**minima[z];d*=sig(z,minima[z])
        for r in children[z]:
            if y%r==0:
                g=val(y,r);g+=g%2;n*=sig(r,g);d*=r**g
        return n<=2*d
    @cache
    def blocks(z,f):return [(d,strip(v,pool)) for d,v in phi(z,f)]
    @cache
    def amount(z,h,cut):
        den=2 if cut and quota is not None else 1;power=den-(1 if den==2 and quota==z else 0);f=h+h%2;best=B**den+1;maxq=p**min(cp,maxlevel(z,p))*t**min(ct,maxlevel(z,t)) if not cut else 1
        for _ in range(24):
            if z**(f*power)//maxq**2>=best:break
            y=sig(z,f);u,v=val(y,p),val(y,t)
            if y%19 and y%s and u<=cp and v<=ct and (not via or abok(z,f,y)):
                coeff=z**(f*power)*prod(y0 for _,y0 in blocks(z,f) if y0<cut)**den*(quota**val(y,quota) if den==2 else 1) if cut else max(1,z**f//(p**u*t**v)**2)
                best=min(best,coeff*prod(amount(q,val(y,q),cut) for q in children[z] if y%q==0))
            f+=2
        return min(best,max(1,z**(f*power)//maxq**2))
    M=p**cp*t**ct;fee=prod(amount(z,val(D,z),0) for z in roots);K=(X*fee)**10*M**19
    lo=1;hi=M+1
    while lo<hi:
        m=(lo+hi)//2
        if K*(2*T*m-1)**10>U*B**10*m**19:lo=m+1
        else:hi=m
    cuts=[]
    for v in range(ct+1):
        u=0;m=t**v
        while m<lo:m*=p;u+=1
        if u<=cp:cuts.append((m,u,v))
    if not cuts:print(cell,'price without forest');return
    def qbound(m):
        q=2*T*m-1
        while via and (q%19==0 or (q+1)%19==0):q+=4*T*m
        return q
    Q=min(qbound(m) for m,_,_ in cuts);den=2 if quota is not None else 1;assert not quota or quota in seen;
    @cache
    def tree(cut):return prod(amount(z,val(D,z),cut) for z in roots)*(quota**val(S,quota) if quota else 1)
    out=[]
    for m,u,v in cuts:
        mod=4*T*m;q0=2*T*m-1;w=X*qbound(m)
        for z,f in rows.items():
            for n,y in blocks(z,f):
                if y<q0 or z in (p,s,t) and (T*m)%z==0:w*=y;continue
                assert q0>n
                g=gcd(n,mod)
                if (q0-1)%g:w*=y;continue
                step=mod*(n//g);q=q0+mod*(((1-q0)//g*pow(mod//g,-1,n//g))%(n//g));c=y*pow(q,-1,step)%step or step
                if c*q>y or c+step>y//q and (y%c or (y//c)%step!=q%step):w*=y;continue
                if via:
                    def maybe(a):return a>1 and a%19 and (a+1)%19 and pow(2,a-1,a)==1
                    if (y//q-c)//step<10:
                        if not any(y%a==0 and (y//a)%step==q%step and maybe(y//a) for a in range(c,y//q+1,step)):w*=y
                    elif (y//c-q)//step<10:
                        if not any(y%a==0 and maybe(a) for a in range(q,y//c+1,step)):w*=y
        out.append(tree(q0 if profile else Q)*w**den)
    floor=(len(str(min(out)))-1)//den;print(cell,'rich',rich,'slices',len(cuts),'floor',floor,'PASS',min(out)>B**den,flush=True);assert min(out)>B**den
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    sys.set_int_max_str_digits(0)
    if '--split' in sys.argv:
        for cell in ('70,4','38,18','66,4'):
            rec=json.loads((C/('Split'+cell.replace(',','x')+'.json')).read_bytes());z=rec['pivot'];i,j=map(int,cell.split(','));rows={p:486,s:i,t:j};X=prod(b**h for b,h in rows.items());S=prod(sig(b,h) for b,h in rows.items());D=strip(S,prod(rows));h=val(D,z);assert h and (z%4!=1 or (z+1)%s**(i-1));_,ck=loadbook({'ecpp':json.load(gzip.open(R/'JointFrontier2400/Agents/B/Hints7.json.gz'))['ecpp']});assert ck(z);f=h+h%2;seen=[]
            while X*D*z**(f-h)<=B:
                seen.append(f);raw=S*sig(z,f);x=X*z**f;pool=prod(rows)*z
                if raw%19 and val(raw,s)==1 and raw<=2*x and all(raw%b**(j0+1) for b,j0 in {**rows,z:f}.items()) and x*strip(raw,pool)<=B:
                    run(cell,'layer',extra=[(z,f)],profile=True)
                f+=2
            assert f==rec['tail'] and [a[0] for a in rec['leaves']]==seen;print('full split',cell,z,'tail',f,'domain',len(seen),flush=True)
    elif '--quota' in sys.argv:
        run('8,42','layer',3);run('18,42','layer',13)
    elif '--plus-ledger' in sys.argv:
        for n,row in json.loads((C/'PlusRank.json').read_bytes()).items():
            if row[-1]:run(n,'plus')
    elif '--layer-ledger' in sys.argv:
        names=[n for n,row in json.loads((C/'LayerRank.json').read_bytes()).items() if row[-1]]
        for n in names:run(n,'layer')
    elif '--base-ledger' in sys.argv:
        names=[n for n,row in json.loads((C/'BatchRank.json').read_bytes()).items() if row[-1]]
        for n in names:run(n)
    elif '--phase2' in sys.argv:
        delta=json.loads((C/'Phase2/Delta1.json').read_bytes())['closed']
        for n in (sys.argv[2:] or list(delta)):run(n,via=delta[n][0])
    else:
        for n in sys.argv[1:]:
            if not n.startswith('--'):run(n,'layer' if '--layer' in sys.argv else '--rich' in sys.argv)
