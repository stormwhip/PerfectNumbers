"""Replay the new 12 terminals; --grid recomputes the inherited f=16 coordinates."""
from pathlib import Path
import gzip, json, sys
from math import gcd,prod
from functools import cache
from hashlib import sha256
here=Path(__file__).resolve().parent;H=here.parents[2]/'UnifiedEvening2400';A=H/'A';sys.path.insert(0,str(H.parent/'Nov25/Compose'));import Compose as C
Q=10**283;B=10**2400;t=11842464881317660217

def reserve(s,roots,edges,head):
    f=C.Forest(s,roots,edges,head);assert not s.bad and all(z<Q for z in f.V) and all(z<Q for z in s.rows)
    @cache
    def price(z,h):
        h+=h%2;best=B+1
        for _ in range(head):
            n=z**h
            if n>=best:break
            S=C.sigma(z,h);v=n*(C.nonsupport(S,f.U) if S<Q else 1);live=gcd(S,f.U2[z])
            if live!=1:
                for q in f.kids[z]:
                    if live%q==0:v*=price(q,C.valuation(S,q))
            best=min(best,v);h+=2
        return min(z**h,best)
    return Q*f.base*prod(price(z,c) for z,c in f.c.items())

def run(rebuild_grid=False):
    assert __debug__
    pk=json.loads(gzip.decompress((A/'PackedEven432.json.gz').read_bytes()));accepted=json.loads((A/'Accepted.json').read_bytes());assert sha256((A/'PackedEven432.json.gz').read_bytes()).hexdigest()==accepted['sha256']['PackedEven432.json.gz']
    paths=[[(19,432),(t,int(k))]+list(map(tuple,row)) for k,rows in accepted['even'].items() for row in rows];patch=json.loads((here/'Patch.json').read_bytes());assert len(patch)==len(paths)==12 and [r['prefix'] for r in patch]==json.loads(json.dumps(paths));assert [len(accepted['even'][k]) for k in ['6','12','14','16']]==[5,0,0,7]
    grid=json.loads((H/'Pivots/dual432-16.json').read_bytes());assert len(grid)==461 and all(k==2 and 2*19**i*t**j-1>Q for i,j,k in grid)
    if rebuild_grid:
        sys.path.insert(0,str(H));from Dual432 import solve
        assert solve(16)==grid
    @cache
    def prime(q):
        if q<2**64:return C.pc.prime64(q)
        if q==4337178181540035151741:
            fs=[2,2,3,5,7,571,54011,334841784287];assert prod(fs)==q-1 and all(C.pc.prime64(r) for r in fs);return any(pow(g,q-1,q)==1 and all(gcd(pow(g,(q-1)//r,q)-1,q)==1 for r in fs) for g in range(2,40))
        n=q
        for st in pk['certs'][str(q)]:assert st[0]==n;n=C.pc.level(*st)
        return C.pc.prime64(n)
    floors=[]
    for i,(path,pat) in enumerate(zip(paths,patch)):
        assert len(dict(path))==len(path) and all(prime(z) for z,h in path);s=C.State(path);assert not s.conflict
        n=pk['nodes'][str(path[1][1])]
        for z,h in path[2:]:assert n['p']==z;n=n['cases'][str(h)]
        d=pk['trees'][n['tree']];assert list(map(tuple,d['prefix']))==path and 'p' not in n
        r=d['roots']+pat['roots'];e=set(map(tuple,d['edges']));rem=set(map(tuple,pat['removed']));assert rem<=e;e-=rem;e.update(map(tuple,pat['added']));e=sorted(e);h=d['head']
        if path[1][1]==16:
            assert all(C.sigma(z,k)<Q for z,k in path[2:]);sp=[z for z,k in path if k%2]
            if sp:
                assert len(sp)==1 and sp[0]<Q;floors.append(None);print(i,'short fixed Euler',sp[0]);continue
            assert not s.fixed_euler
        C.validate_forest(s,r,e,h,prime)
        L=C.Forest(s,r,e,h).lower()[0] if path[1][1]==6 else reserve(s,r,e,h)
        assert L>B;fl=len(str(L))-1;floors.append(fl);print(i,len(r),len(e),fl,flush=True)
    assert floors==[2415,2470,2560,2610,2660,None,None,2449,2603,None,2582,2736]
    return floors
if __name__=='__main__':run('--grid' in sys.argv)
