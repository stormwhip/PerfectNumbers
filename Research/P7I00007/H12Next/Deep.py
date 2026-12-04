"""Deterministic exact splits beyond the fourth axis on the surviving prefix rows."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import Split as S
G=S.G;T=S.T;C=S.C;E=S.E
D2=json.loads((HERE/'Split.json').read_bytes());G.certs.update(D2['extra']);arc0=S.arc0+D2['arcs']; arc={tuple(v):i for i,v in enumerate(arc0)}
rowsout=[];used=set()
def save():
    ex={str(q):T.D.PC.cert[str(q)] for q in used if str(q) in T.D.PC.cert and str(q) not in G.certs};(HERE/'Deep.json').write_text(json.dumps({'arcs':list(arc)[len(arc0):],'extra':ex,'states':rowsout},separators=(',',':'))+'\n')

def run():
    tasks=[]
    for b,i,j,k,q,leaves in D2['states']:
        for ch in leaves:
            if len(ch)>1 and not ch[-1]:tasks.append((b,i,j,k,[(q,ch[0])],ch[1],ch[2]))
    n=0
    while tasks:
        b,i,j,k,path,roots,idx=tasks.pop(0);rows=[(7,18),(E.P,12),*zip(G.axes,[i,j,k]),*path];s=C.State(rows,present=E.BRANCHES[b][0],absent=E.BRANCHES[b][1]);es=[list(arc)[x] for x in []] if not idx else [al[x] for al in [list(arc)] for x in idx];short=sorted(roots,reverse=True)[:6];opts=[(len(ls),-q,q,ls) for q in short for ls in [S.candidates(s,roots,es,q)]];_,_,q,ls=min(opts);leaf=[];left=[]
        for l in ls:
            z=S.grow(rows+[(q,l)],b,roots,es,(q,l));
            if len(z)==1:leaf.append([l]);continue
            rs,ee,fl,done=z;ids=[];used.update(rs)
            for edge in ee:
                yz=tuple(edge);used.update(yz)
                if yz not in arc:arc[yz]=len(arc)
                ids.append(arc[yz])
            leaf.append([l,rs,ids,fl,done]);
            if not done:
                left.append(l)
                if len(path)<9:tasks.append((b,i,j,k,path+[(q,l)],rs,ids))
        rowsout.append([b,i,j,k,path,q,leaf]);n+=1;print('deep',n,'remain',len(tasks),'prefix',b,i,j,k,'depth',len(path)+1,'candidate',ls,'left',left,flush=True);save()
if __name__=='__main__':run()
