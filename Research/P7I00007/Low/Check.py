"""Independent cold checker: no imports from Exact, Refine, or Compose. Run without -O."""
from functools import cache
from math import gcd,prod
from pathlib import Path
import sys,json,gzip
HERE=Path(__file__).resolve().parent;R=HERE.parents[1];DATA=R/'FlashOvernight2400/Keys7low/718/certs'
sys.path.insert(0,str(R/'NightSevenForest/Release'));import PrimeCheck
D0=json.loads((DATA/'Residual718.json').read_bytes())['rows'];ec=json.loads(gzip.decompress((DATA/'ecpp718_subset.json.gz').read_bytes()));ec.update(json.loads((DATA/'ecpp718_new.json').read_bytes()))
B=10**2400;P=4534166740403
@cache
def certified(z):
    x=z
    if x>=2**64:
        for row in ec[str(z)]:assert row[0]==x;x=PrimeCheck.level(*row)
    assert PrimeCheck.prime64(x);return True

def strip(n,pool):
    while (g:=gcd(n,pool))>1:n//=g
    return n

def val(n,q):
    v=0
    while n%q==0:n//=q;v+=1
    return v

def raw(q,j):return (q**(j+1)-1)//(q-1)
def axisdomain(X,q):
    j=1
    while X*q**j<=B:
        if j%2==0 or j%4==q%4==1:yield j
        j+=1

def expand(r):
    ll=[]
    for a,b,d in r:
        assert 1<=a<=b and d>=1 and (b-a)%d==0;ll.extend(range(a,b+1,d))
    assert len(ll)==len(set(ll));return ll

def merge(a,b):
    x,y=a;u,v=b
    return min(B+1,x*u),min(B+1,x*v,y*u)

class Replay:
    def __init__(self,h,b,ax=(),js=()):
        rec=D0[str(h)]; rows=self.rows=dict([(7,18),(P,h),*zip(ax,js)]); ban=self.ban=19*(5 if b=='3' else 3 if b=='5' else 15);present={int(b)} if b!='neither' else set();self.odd=sum(j%2 for j in rows.values())
        X=self.X=prod(q**j for q,j in rows.items());sig=prod(raw(q,j) for q,j in rows.items());S=self.S=sig>>self.odd;D=S//gcd(S,X)
        self.dead=(self.odd>1 or any(j%2 and (q%4!=1 or j%4!=1) for q,j in rows.items()) or gcd(X*S,ban)!=1 or gcd(D,X)>1 or sig>2*X or X*D>B)
        if self.dead:return
        f=rec['best_forest'];edges={int(y):int(z) for y,z in f['owners']}; roots0={int(q) for q in f['roots']}; universe=roots0|set(edges)|present
        # Restrict donor to original support branch first (vertices behind a banned ancestor disappear).
        pool0=(roots0|present).copy()
        while (more:={y for y,z in edges.items() if z in pool0 and ban%y!=0}-pool0):pool0.update(more)
        roots=self.roots={q for q in pool0 if q not in rows and (D%q==0 or q in present)}; active=roots.copy()
        while (more:={y for y,z in edges.items() if y in pool0 and z in active and y not in rows}-active):active.update(more)
        self.kids={z:[] for z in active}
        for q in active-roots:self.kids[edges[q]].append(q)
        self.nedges=len(active-roots);assert all(certified(q) for q in active);self.pool=X*D*prod(active-roots)*prod(present); self.head=f['head'];self.lo={q:max(1,val(D,q)) for q in roots};self.base=X*D//prod(q**val(D,q) for q in roots)
        self.cell=cache(self._cell)
    def entry(self,q,j,check=False):
        n=q**j; e=j%2;sa=raw(q,j);s=sa>>(e);bad=(B+1,B+1)
        if gcd(sa,self.ban)!=1 or e and (q%4!=1 or j%4!=1 or self.odd):return bad
        if check and any(val(self.S*s,z)>a for z,a in self.rows.items()):return bad
        a=n*strip(s,self.pool)
        if a>B:return bad
        pair=(B+1 if e else a,a)
        for y in self.kids[q]:
            if s%y==0:pair=merge(pair,self.cell(y,val(s,y)))
        return pair
    def _cell(self,q,lo):
        a=b=B+1
        for step in [2,4]:
            if step==4 and (self.odd or q%4!=1 or gcd(q+1,self.ban)>1):continue
            j=lo+(int(step==4)-lo)%step;count=0
            while count<self.head and q**j<(a if step==2 else b):
                if gcd(raw(q,j),self.ban)==1:
                    count+=1;x,y=self.entry(q,j);a=min(a,x);b=min(b,y)
                j+=step
            if step==2:a=min(a,q**j)
            b=min(b,q**j)
        return a,b
    def other(self,axes):
        v=(self.base,self.base)
        for q in self.roots-set(axes):v=merge(v,self.cell(q,self.lo[q]))
        return v
    def clear(self):
        if not self.dead:self.cell.cache_clear()

def main():
    assert __debug__ and certified(P) and raw(7,18)==419*P
    # 7|N and 3|N force 3^2|N; 5|N as well would be abundant.
    assert raw(7,18)*13*6>2*7**18*9*5
    cert=json.loads((HERE/'Certificate.json').read_bytes()); pref=json.loads((HERE/'Prefix.json').read_bytes());assert set(pref)=={'6','12'} and set(cert)=={'2','4','6','12'}
    for h in [12,6,2,4]:
        fac=dict((int(q),c) for q,c in D0[str(h)]['factors']);assert all(certified(q) for q in fac) and prod(q**c for q,c in fac.items())==419*raw(P,h); A,Y,T=sorted(fac,reverse=True)[:3]
        assert set(cert[str(h)])=={'3','5','neither'} and (h not in [6,12] or set(pref[str(h)])==set(cert[str(h)]))
        for b,C in cert[str(h)].items():
            r=Replay(h,b);assert not r.dead and [A,Y]==C['axes'] and sorted(r.roots)==C['roots'] and r.nedges==C['edges']; d=[list(axisdomain(r.X,z)) for z in [A,Y]];assert d==[expand(k) for k in C['domains']]
            tails=r.other([A,Y]);ct=0;live=set();tab=[{e:r.entry(q,e,True) for e in dom} for q,dom in zip([A,Y],d)]
            for i in d[0]:
                part=merge(tails,tab[0][i]);v=val(r.S*(raw(A,i)>>(i%2)),Y)
                for j in d[1]:
                    if i%2 and j%2:continue
                    ct+=1
                    if merge(part,tab[1][j])[1]<=B and j>=v and val(raw(Y,j),A)<=i:live.add((i,j))
            g=[(i,j) for row in C['complement_groups'] for i in expand(row['first']) for j in expand(row['second'])];assert set(g)==live and len(g)==len(live)==C['surviving_pairs'] and ct==C['euler_legal_pairs'];r.clear()
            if h in (2,4):
                print('PASS',h,b,'domain',ct,'pair survivors',len(live),flush=True);continue
            if h==12:
                domains3=[k for i,j in live for k in axisdomain(r.X*A**i*Y**j,T)]
                assert max(domains3)==62 and len(domains3)=={'3':434,'5':646,'neither':356}[b]
            finals=[]
            for i,j in sorted(live):
                s=Replay(h,b,[A,Y],[i,j]);
                if s.dead or s.other([])[1]>B:s.clear();continue
                if h!=12:finals.append((i,j));s.clear();continue
                oth=s.other([T]);assert T in s.roots
                for k in axisdomain(s.X,T):
                    if k<s.lo[T] or merge(oth,s.entry(T,k,True))[1]>B:continue
                    last=Replay(h,b,[A,Y,T],[i,j,k]);
                    if not last.dead and last.other([])[1]<=B:finals.append((i,j,k))
                    last.clear()
                s.clear()
            ref=pref[str(h)][b]; vals=[(i,j,k) for i,j,rr in ref for k in expand(rr)] if h==12 else list(map(tuple,ref)); assert sorted(vals)==finals,(h,b,len(vals),len(finals));print('PASS',h,b,'domain',ct,'pair survivors',len(live),'after exact prefix',len(finals),flush=True)
if __name__=='__main__':main()
