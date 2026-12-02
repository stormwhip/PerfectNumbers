"""Discovery of a third exact split under an open Novel case."""
import argparse
from collections import defaultdict
from functools import cache
import json
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
sys.path[:0]=[str(H.parent/'Novel'),str(H.parent),str(H.parent.parent/'LowKeys')]
from Replay import C,Q,B
from Recheck import child_domain
from SplitProbe import make_forest
from Assemble import compact


def main():
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('f',type=int);a.add_argument('g',type=int);a.add_argument('q',type=int)
    a.add_argument('--limit',type=int,default=50000);a.add_argument('--rounds',type=int,default=20)
    a.add_argument('--values',type=int,nargs='*');a.add_argument('--head',type=int,default=24)
    a.add_argument('--fixed',type=int,nargs=2,action='append',default=[],metavar=('P','E'))
    args=a.parse_args()
    from Donors import donors,compute_factors
    w=H/'Work';f,g,q=args.f,args.g,args.q
    old=json.loads(next((H.parent/'Novel/Work').glob(f'p{f}-*.json')).read_bytes());z=old['pivot']
    hint=next(x for x in old['records'] if x['g']==g)
    rows=[(7,24),(Q,f),(z,g)]
    suffix=''
    for p,e in args.fixed:
        first,_=child_domain(rows,(19,),p)
        rows=first[str(e)]
        suffix+=f'-{p}-{e}'
    if suffix:suffix+=f'-{q}'
    ds,tail=child_domain(rows,(19,),q)
    print(f,g,q,list(ds),tail,flush=True)
    labels,adj,book=donors();labels|=set(book)|set(hint['roots'])
    for s,r in hint['owners']:adj.setdefault(r,set()).add(s)
    @cache
    def factor(p,e):return set(compute_factors(p,e,args.limit))
    out=w/f'r{f}-{g}{suffix}.json'; got=json.loads(out.read_bytes()) if out.exists() else {}
    for h,rr in ds.items():
        if args.values and int(h) not in args.values or h in got:continue
        st=C.State(rr); roots,edges=make_forest(st,labels|factor(q,int(h)),adj,4500)
        seen=set(roots)|{s for s,r in edges};tried=set()
        for i in range(args.rounds+1):
            F=C.Forest(st,roots,edges,args.head,record=True);mass,m=F.lower()
            print(f,g,h,i,len(str(mass))-1,flush=True)
            if mass>B:
                result=compact(st,{'roots':roots,'owners':edges,'head':args.head})
                used=set(result['roots'])|{p for p,_ in result['owners']}|{q,z}
                result['ecpp']={str(p):book[p] for p in used if p>=2**64 and p in book}
                result['missing']=[p for p in sorted(used) if p>=2**64 and p not in book]
                got[h]=result;out.write_text(json.dumps(got),encoding='ascii');break
            if i==args.rounds:break
            n=len(seen)
            for p,e,c in sorted(F.witness(m),key=lambda row:-row[2]):
                if (p,e) in tried or c<2 or p.bit_length()*e>3800:continue
                tried.add((p,e))
                for s in sorted(factor(p,e)-seen-set(st.rows)-set(st.bad)):
                    seen.add(s)
                    if st.D%s==0:roots.append(s)
                    else:edges.append((s,p))
            if n==len(seen):break


if __name__=='__main__':main()
