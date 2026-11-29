"""Transfer certified owner trees to exact child domains of (7,34)/first 10."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from First18 import H,O,inputs,T,C,B,child_domain,Recheck,cache
from Recheck import exact_absence_bound

P=[(7,34),(T,10)]; old,unused=inputs(); tr=json.loads((O/'Work/R101/Best10.json').read_bytes()); Q=max(tr['roots']); bad=(19,)

def transfer(s):
    vs=set(tr['roots'])|{q for q,z in tr['owners']}; free=vs-set(s.rows)-set(s.bad); roots=sorted(q for q in free if s.D%q==0); seen=set(roots); children={}
    for q,z in tr['owners']: children.setdefault(z,[]).append(q)
    edges=[]; stack=roots.copy()
    while stack:
        z=stack.pop()
        for q in children.get(z,[]):
            if q not in seen and q in free:
                edges.append((q,z)); seen.add(q); stack.append(q)
    return roots,edges

def main():
    assert __debug__
    assert str(10) in child_domain(P[:1],bad,T)[0]
    sub,tail=child_domain(P,bad,Q); print('pivot,domain,tail',Q,list(sub),tail,flush=True)
    large=(set(tr['roots'])|{q for q,z in tr['owners']})-set(map(int,old['ecpp']))-set(map(int,old['pocklington'])); need=sorted(q for q in large if q>=2**64)
    if '--make' in sys.argv:
        from Discover18 import certify
        extra=certify(need); (H/'SplitChains.json').write_text(json.dumps(extra,separators=(',',':'))+'\n')
    ck=cache(Recheck(old['ecpp']|json.loads((H/'SplitChains.json').read_bytes()),old['pocklington']).prime); assert ck(Q)
    closed=[]; keeps=[]
    for ks,prefix in sub.items():
        s=C.State(prefix); assert not s.conflict and s.bad==bad
        r,e=transfer(s); C.validate_forest(s,r,e,tr['head'],ck)
        a=C.Forest(s,r,e,tr['head']).lower()[0]; b=exact_absence_bound(prefix,r,e,tr['head'],bad,B); print(ks,len(r),len(e),len(str(a))-1,len(str(b))-1,flush=True); (closed if min(a,b)>B else keeps).append(int(ks))
    assert list(map(int,sub))==[1,2,4,5,6,9,10,12] and tail==26
    assert closed==[1,4,5,6,9,10,12] and keeps==[2]
    print('CLOSED',closed,'OPEN',keeps,flush=True)
if __name__=='__main__':main()
