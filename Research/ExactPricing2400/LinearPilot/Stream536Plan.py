"""Planning/synthetic controls only; never starts mass or fiber CRT enumeration."""
import sys
from bisect import bisect_left,bisect_right
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PowerResidueJoin import allowed_power,F,need

X=(538,29,71,197,211,239,379)
Y=(49,43,113,127,281,337)
LO=195032209867186527264
HI=977476537315488130262
LIST_CAP=20_000_000
PAIR_CAP=100_000_000


def stream(fs):
    """Exact CRT recursion. Only one path is live; x in [0,m)."""
    params=[];m=1
    for p,classes in fs:
        need(gcd(p,m)==1 and len(classes)==len(set(classes)) and classes and
             all(0<=r<p for r in classes),'invalid CRT alphabet')
        params.append((p,m,pow(m,-1,p),tuple(classes)));m*=p
    def dfs(i,x):
        if i==len(params):yield x;return
        p,head,inv,classes=params[i]
        for r in classes:
            yield from dfs(i+1,x+head*((r-x)*inv%p))
    return m,dfs(0,0)


def aligned(lo,hi,x,a,b,s):
    """Inclusive k range in x+a*k, then translate to sorted resident keys."""
    if hi<x:return ()
    l=max(0,(lo-x+a-1)//a)
    r=min(b-1,(hi-x)//a)
    if l>r:return ()
    u=l+s;v=r+s
    if u>=b:return ((u-b,v-b),)
    if v>=b:return ((u,b-1),(0,v-b))
    return ((u,v),)


def shifted_stream(fs,b):
    a=prod(p for p,_ in fs);inv=pow(a,-1,b)
    components=[]
    for p,classes in fs:
        z=a//p;weight=z*pow(z,-1,p)
        us=[r*weight%a for r in classes]
        components.append([(u,u*inv%b) for u in us])
    def dfs(i,x,s):
        if i==len(components):yield x,s;return
        for u,v in components[i]:
            xx=x+u;wrap=xx>=a
            yield from dfs(i+1,xx-wrap*a,(s+v-wrap)%b)
    return dfs(0,0,0)


def make_index(ts,b,nb):
    d=(b+nb-1)//nb
    return d,[bisect_left(ts,i*d) for i in range(nb+1)]


def tiny_join(xf,yf,lo,hi):
    # Python boxed list is allowed ONLY for synthetic controls. Production
    # must use one fixed packed uint64 resident array, no x array or copy.
    a,xs=stream(xf);b,ys=stream(yf)
    need(a*b<=2500 and 0<=lo<=hi<a*b,'synthetic-only window')
    inv=pow(a,-1,b);ts=sorted(y*inv%b for y in ys)
    need(len(ts)==len(set(ts)),'duplicate resident CRT key')
    L,l0=divmod(lo,a);H,h0=divmod(hi,a)
    d,index=make_index(ts,b,4)
    ans=[];ref={(x,x*inv%b) for x in xs};actual=set()
    for x,s in shifted_stream(xf,b):
        need((x,s) not in actual,'duplicate streamed CRT key');actual.add((x,s))
        l=L+(x<l0);r=H-(x>h0)
        if l>r:want=[]
        else:want=sorted((k+s)%b for k in range(l,r+1))
        intervals=aligned(lo,hi,x,a,b,s)
        need(sorted(t for lo2,hi2 in intervals for t in range(lo2,hi2+1))==want,'predivided interval mismatch')
        for l,r in intervals:
            pl=l//d;pr=r//d
            first=bisect_left(ts,l,index[pl],index[pl+1]);past=bisect_right(ts,r,index[pr],index[pr+1])
            for i in range(first,past):
                ans.append(x+a*((ts[i]-s)%b))
    need(actual==ref,'streamed coordinates missing')
    return ans


def controls():
    # Force 0, high endpoint, empty windows, wrapped and nonwrapped shifts,
    # multiple simultaneous classes on both sides, and intentionally reject
    # duplicate, out-of-range, and noncoprime inputs.
    xs=((3,[0,2]),(5,[0,3,4]));ys=((7,[0,1,5,6]),)
    for lo in range(105):
        for hi in range(lo,105):
            want=[n for n in range(lo,hi+1) if all(n%p in rs for p,rs in (*xs,*ys))]
            got=tiny_join(xs,ys,lo,hi)
            need(sorted(got)==want,'missing/duplicate/wrong CRT result')
    for fs in (((3,[0,0]),),((3,[3]),),((3,[0]),(9,[0]))):
        try:stream(fs)
        except ValueError:pass
        else:raise ValueError('invalid CRT input accepted')
    print('PASS 5565 exact endpoint/multiplicity windows + malformed alphabets')


def plan():
    alphabets={538:[1],49:allowed_power(F.A,7,1,7)}
    for p in (*X,*Y):
        if p in alphabets:continue
        need(p in F.P and F.A%p!=0 and (p-1)%7==0,'invalid ordinary modulus')
        alphabets[p]=[y for y in range(1,p) if pow(F.A*pow(y,-1,p)%p,(p-1)//7,p)==1]
        need(len(alphabets[p])==(p-1)//7,'ordinary image cardinality')
    need(alphabets[49]==[6,10,16,33,39,43],'wrong 49 classes')
    a=prod(X);b=prod(Y);nx=prod(len(alphabets[p]) for p in X);ny=prod(len(alphabets[p]) for p in Y)
    need(0<LO<=HI<a*b and gcd(a,b)==1 and b<2**64 and ny+len(X)+len(Y)<LIST_CAP,'infeasible streamed allocation')
    print('a,b,M',a,b,a*b,'stream,resident',nx,ny,'bytes',8*ny,'projected',nx*ny*(HI-LO+1)//(a*b))


if __name__=='__main__':
    controls();plan()
