"""Independent offline arithmetic. No factor bank and no forest-producer import."""
import sys,json,gzip
from functools import cache
from pathlib import Path
from math import gcd,prod
HERE=Path(__file__).resolve().parent;R=HERE.parents[1];sys.path.insert(0,str(R/'NightSevenForest/Release'));import PrimeCheck as PC
B=10**2400;P=4534166740403
F=R/'FlashOvernight2400/Keys7low/718/certs';frozen=json.loads((F/'Residual718.json').read_bytes()); axes=sorted([int(q) for q,c in frozen['rows']['12']['factors']],reverse=True)[:3]
chains=json.loads(gzip.decompress((F/'ecpp718_subset.json.gz').read_bytes()));chains.update(json.loads((F/'ecpp718_new.json').read_bytes()));chains.update(json.loads(gzip.decompress((R/'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))['ecpp']);chains.update(json.loads((F/'Closed718_h8.json').read_bytes())['ecpp']);assert __debug__
@cache
def prime(q):
    assert type(q)==int and q>2
    if q>=2**64:
        for row in chains[str(q)]:assert row[0]==q;q=PC.level(*row)
    assert PC.prime64(q);return True

def sigma(z,e):return (z**(e+1)-1)//(z-1)
def val(x,p):
    w=0
    while not x%p:x//=p;w+=1
    return w

def test(b,rows,roots,owners,head,axis=None):
    assert 1<=head<=1024 and len(set(z for z,e in rows))==len(rows);X=prod(z**e for z,e in rows);D=prod(sigma(z,e)//(1+e%2) for z,e in rows);D//=gcd(D,X);fixed={z for z,e in rows};assert all(prime(z) for z in fixed);eused=sum(e%2 for z,e in rows);assert eused<=1 and all(e>0 and (e%2==0 or z%4==e%4==1) for z,e in rows);pres={'3':{3},'5':{5},'neither':set()}[b];ban={'3':95,'5':57,'neither':285}[b]
    assert gcd(D,X)==1 and gcd(D*X*prod(pres),ban)==1;K=set(roots);V=K|{q for q,z in owners}; assert len(roots)==len(K) and len(K)+len(owners)==len(V);assert all(prime(z) and ban%z and z not in fixed for z in V);assert all(D%q==0 or q in pres for q in K);kids={z:[] for z in V}
    for q,z in owners:assert z in V and D%q and q not in pres;kids[z].append(q)
    seen=set();queue=list(K)
    while queue:
        z=queue.pop();assert z not in seen;seen.add(z);queue.extend(kids[z])
    assert V==seen
    pool=X*D*prod(V-K)*prod(pres-fixed)
    def combine(a,b):return min(B+1,a[0]*b[0]),min(B+1,a[1]*b[0],a[0]*b[1])
    @cache
    def cell(z,lo):
        a=f=B+1
        for sp in [False,True]:
            if sp and (eused or z%4!=1 or gcd(z+1,ban)>1):continue
            step=4 if sp else 2; e=lo+(int(sp)-lo)%step;n=0
            while n<head and z**e<(f if sp else a):
                sg=sigma(z,e)
                if gcd(sg,ban)==1:
                    n+=1;sg//=1+int(sp); c=sg
                    while (g:=gcd(c,pool))>1:c//=g
                    w=c*z**e;cost=(B+1 if sp else w,w)
                    for q in kids[z]:
                        if sg%q==0:cost=combine(cost,cell(q,val(sg,q)))
                    a=min(a,cost[0]);f=min(f,cost[1])
                e+=step
            if not sp:a=min(a,z**e)
            f=min(f,z**e)
        return a,f
    if axis is not None:
        q=axis;assert q in K; others=(X*D//prod(z**val(D,z) for z in K),)*2
        for z in K-{q}:others=combine(others,cell(z,max(1,val(D,z))))
        out=[];j=max(1,val(D,q)); S0=prod(sigma(z,e)//(1+e%2) for z,e in rows)
        while q**j*min(others)<=B:
            power=q**j; sg=sigma(q,j); t=sg//(1+j%2)
            if (j%2==0 or not eused and j%4==q%4==1) and gcd(sg,ban)==1 and all(val(t*S0,z)<=e for z,e in rows):
                c=t
                while (g:=gcd(c,pool))>1:c//=g
                a=power*c;pair=(B+1 if j%2 else a,a)
                for y in kids[q]:
                    if t%y==0:pair=combine(pair,cell(y,val(t,y)))
                if combine(others,pair)[1]<=B:out.append(j)
            j+=1
        cell.cache_clear();return out
    # Root component products are uncapped to reproduce the recorded exact floor.
    mass=X*D//prod(q**val(D,q) for q in K); costs=[cell(q,max(1,val(D,q))) for q in sorted(K)];total=mass*prod(x for x,y in costs);v=min([total]+[total//x*y for x,y in costs]);cell.cache_clear();return v

def check():
    d=json.loads((HERE/'State.json').read_bytes());chains.update(d['extra']);prefix=json.loads((HERE.parent/'Low/Prefix.json').read_bytes())['12'];want={(b,i,j,k) for b,g in prefix.items() for i,j,rr in g for a,z,s in rr for k in range(a,z+1,s)}; arcs=d['arcs'];seen=set(); assert len(want)==142;un=[]
    for b,i,j,k,rs,ix,fl,cls in d['states']:
        key=(b,i,j,k);assert key in want-seen; seen.add(key);v=test(b,[(7,18),(P,12),*zip(axes,[i,j,k])],rs,[arcs[t] for t in ix],d['head']);assert v>B if cls else v<=B;assert 10**fl<=v<10**(fl+1)
        if not cls:un.append([*key,fl])
    assert want==seen;print('h12 forest states:',len(seen),'closed:',len(seen)-len(un),'open:',len(un));return un
def refinements():
    base=json.loads((HERE/'State.json').read_bytes());arcs=base['arcs'];pool={(b,i,j,k,()):(rs,ix) for b,i,j,k,rs,ix,fl,cls in base['states'] if not cls}; counts=[]
    for stage in ['Split','Deep']:
        d=json.loads((HERE/(stage+'.json')).read_bytes());arcs.extend(d['arcs']);chains.update(d['extra']);n=0
        for record in d['states']:
            if stage=='Split':b,i,j,k,q,ch=record;path=()
            else:b,i,j,k,pp,q,ch=record;path=tuple(map(tuple,pp))
            key=b,i,j,k,path;rs,ix=pool.pop(key);rows=[(7,18),(P,12),*zip(axes,[i,j,k]),*path];es=[arcs[x] for x in ix];assert test(b,rows,rs,es,base['head'],axis=q)==[x[0] for x in ch]
            for row in ch:
                l=row[0];pref=rows+[(q,l)];assert len(set(z for z,e in pref))==len(pref)
                if len(row)==1:
                    X=prod(z**e for z,e in pref);sg=prod(sigma(z,e) for z,e in pref);S=sg//2**sum(e%2 for z,e in pref);D=S//gcd(X,S);ban={'3':95,'5':57,'neither':285}[b];assert gcd(D,X)>1 or gcd(X*S,ban)>1 or sg>2*X or X*D>B;continue
                _,K,nn,fl,done=row;v=test(b,pref,K,[arcs[t] for t in nn],base['head']);assert (v>B)==done and 10**fl<=v<10**(fl+1)
                if not done:pool[b,i,j,k,path+((q,l),)]=(K,nn)
            n+=1
        counts.append(n);print(stage,'split nodes',n,'open subbranches',len(pool),'open original triples',len({p[:4] for p in pool}),flush=True)
    if pool: print('residual states:',sorted(pool),flush=True)
    return pool
if __name__=='__main__':
    check();assert not refinements(),'nonempty h12 complement';print('PASS: h=12 EXCLUDED (all 142 support triples)')
