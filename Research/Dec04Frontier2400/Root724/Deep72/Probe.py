"""Discovery-only continuation after the residual fixed-exponent chain."""
import argparse,json,sys
from functools import cache
from pathlib import Path
H=Path(__file__).resolve().parent
P=H.parent
sys.path[:0]=[str(P/'Novel'),str(P),str(P.parent/'LowKeys')]
from Replay import C,Q,B
from Recheck import child_domain
from SplitProbe import make_forest
from Assemble import compact

ROWS=[(7,24),(Q,72),(1134853729106165863591,4),(2105593313,6),(2551,2),(251,2),(1471,2)]


def main():
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('pivot',type=int)
    a.add_argument('--fix',nargs=2,type=int,action='append',default=[])
    a.add_argument('--f66',action='store_true')
    a.add_argument('--limit',type=int,default=100000);a.add_argument('--rounds',type=int,default=25)
    u=a.parse_args()
    from Donors import donors,compute_factors
    rows=[(7,24),(Q,66),(1081537858538993882401847,2)] if u.f66 else ROWS.copy()
    path=[66] if u.f66 else []
    for r,e in u.fix:
        children,_=child_domain(rows,(19,),r);rows=children[str(e)];path.extend((r,e))
    pivot=u.pivot
    d,t=child_domain(rows,(19,),pivot)
    print('domain',list(d),'bare_tail',t,flush=True)
    old=json.loads(next((P/'Novel/Work').glob(f'p{66 if u.f66 else 72}-*.json')).read_bytes())
    seed=next(e for e in old['records'] if e['g']==(2 if u.f66 else 4))
    labels,edges,book=donors();labels|=set(book)|set(seed['roots'])
    for p,s in seed['owners']:edges.setdefault(s,set()).add(p)
    @cache
    def factors(p,e):return set(compute_factors(p,e,u.limit))
    primes=labels.union(*(factors(p,e) for p,e in rows))
    output=H/'Work'/('find'+'-'.join(map(str,[*path,pivot]))+'.json')
    done=json.loads(output.read_bytes()) if output.exists() else {}
    for k,rr in d.items():
        if k in done:continue
        st=C.State(rr); roots,es=make_forest(st,primes|factors(pivot,int(k)),edges,4500)
        seen=set(roots)|{p for p,_ in es}; examined=set()
        for i in range(u.rounds+1):
            ff=C.Forest(st,roots,es,30,record=True); x,m=ff.lower(); print(k,i,len(str(x))-1,flush=True)
            if x>B:
                leaf=compact(st,{'roots':roots,'owners':es,'head':30})
                subjects=set(leaf['roots'])|{p for p,_ in leaf['owners']}|{r for r,_ in rows}|{pivot}
                chains={str(p):book[p] for p in subjects if p>=2**64 and p in book}
                need=sorted(p for p in subjects if p>=2**64 and str(p) not in chains)
                done[k]={'forest':leaf,'book':chains,'need':need};output.write_text(json.dumps(done),encoding='ascii');break
            n=len(seen)
            for p,e,c in sorted(ff.witness(m),key=lambda x:-x[2]):
                if (p,e) in examined or c<2 or p.bit_length()*e>3800:continue
                examined.add((p,e))
                for r in sorted(factors(p,e)-seen-set(st.rows)-set(st.bad)):
                    seen.add(r)
                    if st.D%r==0:roots.append(r)
                    else:es.append((r,p))
            if n==len(seen):break


if __name__=='__main__':main()
