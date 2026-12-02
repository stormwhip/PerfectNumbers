"""Targeted factor-only exact size/abundance discovery on f166; no donor tree."""
import json,sys
from functools import cache
from pathlib import Path
from math import prod
H=Path(__file__).resolve().parent
R=H.parents[2]
sys.path[:0]=[str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'Dec04Frontier2400/LowKeys')]
from Recheck import C,B,child_domain
A=17524520117257100848430454128587
Z=1401893420449242755720400276112069
ROWS=[(13,4),(30941,166)]
BAD=(19,7,11,31)


def main():
    sys.set_int_max_str_digits(0)
    from Donors import compute_factors
    @cache
    def f(p,e):return set(compute_factors(p,e,65000))
    seed=f(30941,166)
    def leaf(rows):
        s=C.State(rows);cand=seed.union(*(f(p,e) for p,e in rows[2:])); rt=sorted(p for p in cand if p not in s.rows and p not in s.bad and s.D%p==0)
        if C.Forest(s,rt,[],24).lower()[0]>B:
            # Smallest strictly winning set found by one-at-a-time removal.
            for q in list(rt):
                test=[p for p in rt if p!=q]
                if C.Forest(s,test,[],24).lower()[0]>B:rt=test
            return {'roots':rt,'owners':[],'head':24}
        for q in range(3,2500,2):
            if C.pc.prime64(q) and q not in s.rows and q not in s.bad and s.D%q==0 and q not in rt:rt.append(q)
        v=[(p,C.valuation(s.D,p)) for p in rt]; atoms=rows+v
        if prod(C.sigma(p,e) for p,e in atoms)>2*prod(p**e for p,e in atoms):return {'abundance':rt}
        print('open floor',len(str(C.Forest(s,rt,[],24).lower()[0]))-1,'roots',rt,flush=True)
        return None
    ds,tail=child_domain(ROWS,BAD,A);out={};partial={}
    for k,rr in ds.items():
        print('case',k,flush=True); l=leaf(rr)
        if l is not None:out[k]=l
        else:
            d,t=child_domain(rr,BAD,Z); z={}
            for j,rows in d.items():
                print('inner',k,j,flush=True); v=leaf(rows)
                if v is not None:z[j]=v
                else:
                    q={(6,1):33549059558432987,(6,2):4172622425263009186106182733041711389110509850711870432006207161,
                       (10,2):2065517791}.get((int(k),int(j)))
                    if q:
                        sub,_=child_domain(rows,BAD,q); w={}
                        for h,ch in sub.items():
                            print('last',k,j,h,flush=True); t=leaf(ch)
                            if t is not None:w[h]=t
                        if w:z[j]={'pivot':q,'cases':w}
            if z.keys()==d.keys():out[k]={'pivot':Z,'cases':z}
            elif z:partial[k]={'pivot':Z,'cases':z}
        (H/'Work'/'candidate.json').write_text(json.dumps({'closed':out,'partial':partial}),encoding='ascii')

if __name__=='__main__':main()
