from Probe import *
from Abundancy import bans
from fractions import Fraction as F
from math import gcd,prod

def reprice(d,rows=None,extra=()):
    rows=d['rows'] if rows is None else rows;ss=C.State(rows);allV=set(d['roots'])|{p for p,q in d['owners']};roots=sorted(p for p in allV if p not in ss.rows and ss.D%p==0); seen=set(roots); todo=roots.copy();kids={}; edges=[]
    for p,q in d['owners']:kids.setdefault(q,[]).append(p)
    while todo:
        q=todo.pop()
        for p in kids.get(q,[]):
            if p not in seen and p not in ss.rows:todo.append(p);seen.add(p);edges.append((p,q))
    bad=bans(dict(rows=rows,roots=roots));
    if bad is None:return B+1,None
    bad=list(set(bad)|set(extra));ss=C.State(rows,absent=bad)
    if ss.conflict:return B+1,None
    ff=FastForest(ss,roots,edges,192,record=True);v,m=ff.lower();return v,(bad,list(ff.witness(m)),roots,edges)

def run():
    for label in ('r','z','rz'):
        d=json.loads((CWD/(label+'.json')).read_bytes());v,w=reprice(d);print(label,len(str(v))-1, w[0] if w else '',[(z,h) for z,h,c in w[1]] if w else '',flush=True)
if __name__=='__main__':sys.set_int_max_str_digits(0);run()
