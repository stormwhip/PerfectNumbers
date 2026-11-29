"""Witness-directed recursive forest and post-split transplant for 19,222 row 5."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from First18 import H,C,B,Recheck,cache,child_domain
from Recheck import exact_absence_bound
packet=json.loads(gzip.decompress((H.parents[1]/'AstraFinalAfternoon2400/Overnight19222/Overnight19222.json.gz').read_bytes()));tr=packet['branches'][4]; P=list(map(tuple,tr['prefix']));assert P==[(19,222),(7579985624053,18),(3705121363,22),(108501737266216818637411,10)]

def graft(s,nodes):
    verts=set(tr['roots'])|{q for q,z in nodes}; free=verts-set(s.rows)-set(s.bad); roots=sorted(q for q in free if s.D%q==0); seen=set(roots); kids={}; edges=[];stack=roots.copy()
    for q,z in nodes:kids.setdefault(z,[]).append(q)
    while stack:
        z=stack.pop()
        for q in kids.get(z,[]):
            if q not in seen and q in free:seen.add(q);edges.append((q,z));stack.append(q)
    return roots,edges

def run():
    assert __debug__; row=int(sys.argv[1]) if len(sys.argv)>1 else 5
    assert 1<=row<=5; suffix='' if row==5 else str(row)
    if row!=5:
        j=row-1; tr.clear();tr.update(packet['branches'][j]); P[:]=list(map(tuple,tr['prefix'])); assert [h for q,h in P]==[[222,1,22,2],[222,1,22,16],[222,18,2,10],[222,18,22,6]][j]
        assert [q for q,h in P]==[19,7579985624053,3705121363,3789992812027 if row<=2 else 108501737266216818637411]; exroots=[[2185310438950268819209],[],[629311,12328051,371183958661],[1254751]][j];tr['roots']=tr['roots']+exroots;assert all(C.State(P).D%q==0 for q in exroots)
    ex=json.loads((H/('NineteenEdges'+suffix+'.json')).read_bytes());assert list(ex)==['0'];cc=cache(Recheck(packet['ecpp']|json.loads((H/('NineteenChains'+suffix+'.json')).read_bytes()),{}).prime); assert all(cc(q) for q,h in P); assert all(str(h) in child_domain(P[:i],(),q)[0] for i,(q,h) in enumerate(P) if i)
    for f,d in ex.items():
        f=int(f); prefix=P if not f else child_domain(P,(),629311)[0][str(f)]; s=C.State(prefix);assert not s.conflict and not s.bad
        r,e=graft(s,tr['owners']+d['add']); C.validate_forest(s,r,e,d['head'],cc); a=C.Forest(s,r,e,d['head']).lower()[0];b=exact_absence_bound(prefix,r,e,d['head'],(),B); print('f=',f,'roots/edges',len(r),len(e),'bounds',len(str(a))-1,len(str(b))-1,flush=True); assert min(a,b)>B
if __name__=='__main__':run()
