"""Exact axis branch and dynamic forest rebuilding on stubborn states."""
import sys,json,gzip
from pathlib import Path
from math import gcd,prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import Grow as T
C=T.C;G=T.G;B=T.B;head=G.head
D=json.loads((HERE/'State.json').read_bytes());T.G.certs.update(D['extra']); arc0=D['arcs']; E=G.E
# exact one-axis candidate bound: freeze all other trees and test upper tail with the bare axis.
def candidates(s,roots,edges,z):
    F=C.Forest(s,roots,edges,head);w=F.base; costs=[(F.node(q,F.c[q],0),F.node(q,F.c[q],1)) for q in roots if q!=z];w*=prod(a for a,b in costs);other=min([w]+[w//a*b for a,b in costs]); poss=[]
    for e in range(F.c[z],B.bit_length()+1):
        if other*z**e>B:break
        if not s.possible(z,e,F.c[z]):continue
        S=C.sig_odd(z,e);S0=s.S*S
        if any(S0%q**(t+1)==0 for q,t in s.rows.items()):continue
        mass=z**e*C.nonsupport(S,F.U);kids=[(k,C.valuation(S,k)) for k in F.kids[z] if S%k==0]; ch=[(F.node(k,n,0),F.node(k,n,1)) for k,n in kids]; p=mass*prod(a for a,b in ch);f=min([p]+[p//a*b for a,b in ch]);v=w*p if e%2 else min(w*f,other*p)
        if v<=B:poss.append(e)
    return poss

def grow(rows,b,roots0,edges,extra_axis):
    pres,ban=E.BRANCHES[b];s=C.State(rows,present=pres,absent=ban);X=s.X
    if s.conflict or s.base>B or prod(C.sigma(z,e) for z,e in rows)>2*X:return ('trivial',)
    z,e=extra_axis;ds=set(G.harvest(z,e))|set(T.bank(z,e));u=set(roots0)|{q for q,p in edges}|ds
    roots=sorted(q for q in u if (q in pres or s.D%q==0) and q not in s.rows and q not in s.bad); K=set(roots);active=set(K);o=[];pool={}
    for q,p in edges:pool.setdefault(p,set()).add(q)
    for p,yy in G.arc.items():pool.setdefault(p,set()).update(yy)
    layer=roots
    for dep in range(12):
        nxt=[]
        for p in sorted(layer,reverse=True):
            for q in sorted(pool.get(p,())):
                if q not in active and q not in s.bad and q not in s.rows and s.D%q:active.add(q);o.append((q,p));nxt.append(q)
        layer=nxt
        if not layer:break
    best=0;good=None
    for _ in range(20):
        F=C.Forest(s,roots,o,head,record=True);v,m=F.lower()
        if v>best:best=v;good=o
        if v>B:break
        add={}
        for p,f,c in F.witness(m):
            if c>1:
                for q in sorted(T.bank(p,f)):
                    if q not in F.V and q not in s.bad and q not in s.rows and s.D%q:add.setdefault(q,p)
        if not add:break
        o=o+list(add.items())
    return (roots,good,G.E.V.floor10(best),best>B)

def run():
    allarc={tuple(x):t for t,x in enumerate(arc0)};certs={}; book=[];todo=[s for s in D['states'] if not s[-1]]; ct=0
    for b,i,j,k,roots,idx,_,_ in todo:
        rows=[(7,18),(E.P,12),*zip(G.axes,[i,j,k])];s=C.State(rows,present=E.BRANCHES[b][0],absent=E.BRANCHES[b][1]);oo=[arc0[x] for x in idx]; shortlist=sorted(roots,reverse=True)[:5]; opts=[(len(ls),-q,q,ls) for q in shortlist for ls in [candidates(s,roots,oo,q)]];_,_,q,ls=min(opts); leaves=[]
        for l in ls:
            ans=grow(rows+[(q,l)],b,roots,oo,(q,l));
            if ans==('trivial',):leaves.append([l]);continue
            rs,es,fl,done=ans;ids=[]
            for edge in es:
                edge=tuple(edge)
                if edge not in allarc:allarc[edge]=len(allarc)
                ids.append(allarc[edge]);
            leaves.append([l,rs,ids,fl,done]);
        rem=[x[0] for x in leaves if len(x)>1 and not x[-1]];ct+=not rem;print('node',b,i,j,k,'axis',q,'candidates',ls,'left',rem,'fully closed',ct,flush=True);book.append([b,i,j,k,q,leaves]);
        Q=set(x for edge in allarc for x in edge)|{x for row in book for ch in row[-1] if len(ch)>1 for x in ch[1]};certs={str(q):T.D.PC.cert[str(q)] for q in Q if str(q) in T.D.PC.cert and str(q) not in G.certs};(HERE/'Split.json').write_text(json.dumps({'arcs':list(allarc)[len(arc0):],'extra':certs,'states':book},separators=(',',':'))+'\n')
if __name__=='__main__':run()
