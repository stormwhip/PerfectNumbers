"""Independent cold verifier of adaptive split coverage and conditional forests."""
import sys,json,math
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Verify as V
L=V.L

def candidates(b,i,j,roots,edges,q,head,more=()):
    # independent exact replay of split parent lower bounds; canonical rows assured by Verify.py
    r=L.Replay.__new__(L.Replay);rows=r.rows={7:18,L.P:4,V.A:i,V.Y:j,**dict(more)};pres=set() if b=='neither' else {int(b)};r.ban=19*{'3':5,'5':3,'neither':15}[b];r.odd=sum(e%2 for e in rows.values());X=r.X=math.prod(z**e for z,e in rows.items());S=r.S=math.prod(L.raw(z,e)>>(e%2) for z,e in rows.items());D=S//math.gcd(X,S);r.roots=set(roots);assert q in r.roots;r.kids={x:[] for x in roots}|{x:[] for x,z in edges};r.head=head
    for x,z in edges:r.kids[z].append(x)
    r.lo={z:max(1,L.val(D,z)) for z in roots};r.base=X*D//math.prod(z**L.val(D,z) for z in roots);r.pool=X*D*math.prod(x for x,z in edges)*math.prod(pres);r.cell=cache(r._cell);plain,allow=r.other([q]);out=[]
    e=r.lo[q]
    while allow*q**e<=V.B:
        sig=L.raw(q,e)
        if (e%2==0 or not r.odd and q%4==e%4==1) and math.gcd(sig,r.ban)==1 and (allow if e%2==0 else plain)*q**e*L.strip(sig>>(e%2),r.pool)<=V.B:out.append(e)
        e+=1
    r.cell.cache_clear();return out

# Called by CheckDeep.py for each split after verification of the parent forest.
