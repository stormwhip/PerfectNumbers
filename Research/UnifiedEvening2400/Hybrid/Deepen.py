"""Exact state discovery with exhaustive next-divisor split, then inexpensive support cuts."""
from Forced import *
from Abundancy import bans
sys.path.insert(0,str(H.parents[1]/'AstraFinalAfternoon2400/Overnight7ThirtyFour'));from Recheck import child_domain
from concurrent.futures import ThreadPoolExecutor

def search(arg):
    target=H/'Partitions'/f'whole-2-400067671-{arg}.json';seed=json.loads(target.read_bytes());rows=list(map(tuple,seed['rows']));s=C.State(rows);z=max(seed['roots']);cases,tail=child_domain(rows,s.bad,z);dr=H/'Deep';dr.mkdir(exist_ok=True);print(arg,'split',z,'domain',len(cases),'tail',tail,flush=True)
    def worker(u):
        k,v=u;file=dr/f'{arg}-{k}.json';tr=reroot(v,seed);bad=bans(tr);tr['bad']=bad
        if bad is None:
            tr['floor']=0;tr['abundant']=True
        else:
            st=C.State(v,absent=bad); roots=[p for p in tr['roots'] if p not in bad];seen=set(roots);edges=[]
            for q,z in tr['owners']:
                if z in seen and q not in bad:seen.add(q);edges.append([q,z])
            tr['roots']=roots;tr['owners']=edges;ff=FastForest(st,roots,edges,tr['head']);score=ff.lower()[0];tr['floor']=len(str(score))-1
        file.write_text(json.dumps(tr,separators=(',',':'))+'\n');print(arg,k,tr['floor'],'bans',bad,flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(worker,cases.items()))
if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for a in sys.argv[1:]:search(a)
