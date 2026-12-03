"""Discovery-only donor/valuation hint search for the fixed F168 second pivot."""
import argparse,json,sys
from functools import cache
from pathlib import Path
H=Path(__file__).resolve().parent
R=H.parents[3]
sys.path[:0]=[str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'Dec04Frontier2400/LowKeys'),str(R/'Dec04Frontier2400/Root724/Novel')]
from Recheck import C,B,child_domain
from SplitProbe import make_forest
from Assemble import compact
P=587062252516880486410662191647
T=10068227440673533
ROWS=[(13,4),(30941,168),(P,6)]
BAD=(19,7,11,31)


def main():
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--limit',type=int,default=70000)
    a.add_argument('--rounds',type=int,default=20);a.add_argument('--only',type=int,nargs='*');u=a.parse_args()
    from Donors import donors,compute_factors
    labels,adj,book=donors();labels|=set(book)
    @cache
    def factors(q,e):return set(compute_factors(q,e,u.limit))
    # Donor labels are candidate hints only. Each retained root must truly divide D.
    pool=labels.union(*(factors(q,e) for q,e in ROWS))
    ds,tail=child_domain(ROWS,BAD,T);print(list(ds),tail,flush=True)
    out=H/'Work'/'discovery.json';done=json.loads(out.read_bytes()) if out.exists() else {}
    for k,rows in reversed(tuple(ds.items())):
        if k in done or u.only and int(k) not in u.only:continue
        s=C.State(rows);roots,edges=make_forest(s,pool|factors(T,int(k)),adj,6000)
        used=set(roots)|{q for q,_ in edges};tried=set()
        for i in range(u.rounds+1):
            ff=C.Forest(s,roots,edges,30,record=True);x,m=ff.lower()
            print(k,i,len(str(x))-1,len(roots),len(edges),flush=True)
            if x>B:
                leaf=compact(s,{'roots':roots,'owners':edges,'head':30})
                ns={q for q in leaf['roots']+[q for q,_ in leaf['owners']] if q>=2**64}
                cert={str(q):book[q] for q in ns if q in book}
                done[k]={'leaf':leaf,'cert':cert,'missing':sorted(ns-set(map(int,cert)))}
                out.write_text(json.dumps(done),encoding='ascii');break
            if i==u.rounds:break
            n=len(used)
            for q,e,c in sorted(ff.witness(m),key=lambda x:-x[2]):
                if (q,e) in tried or c<2 or q.bit_length()*e>3800:continue
                tried.add((q,e))
                for r in sorted(factors(q,e)-used-set(s.rows)-set(s.bad)):
                    used.add(r)
                    if s.D%r==0:roots.append(r)
                    else:edges.append((r,q))
            if n==len(used):break


if __name__=='__main__':main()
