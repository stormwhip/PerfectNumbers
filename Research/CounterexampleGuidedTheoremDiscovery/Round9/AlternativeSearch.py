"""Bounded discovery on genuine (13,4) residuals, separate from root-seven trials."""
import argparse
from functools import cache
import json
from pathlib import Path
import runpy
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
D = RESEARCH/'Dec04Frontier2400/Root1304/F150/LowChildren'
U = runpy.run_path(str(D/'Check.py'))
C,B = U['C'],U['B']
BASE = [(13,4),(30941,150),(498301,16)]
SCOPES = {
    'sixteen': BASE+[(18132126970886254222432971875539168655328508228949351,2),
                    (6238738000693961756401718337214853,2)],
    'fortyTwoSix': [(13,4),(30941,150),(498301,42),(20427169357741,6),(9455489387,10)],
    'fortyTwoTwelve': [(13,4),(30941,150),(498301,42),(20427169357741,12),(9455489387,10)],
}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seconds',type=float,default=55)
    p.add_argument('--limit',type=int,default=3000)
    p.add_argument('--bits',type=int,default=1200)
    p.add_argument('--head',type=int,default=48)
    p.add_argument('case',choices=(*SCOPES,'156','130','126','120','112'))
    args=p.parse_args()
    sys.path.insert(0,str(RESEARCH/'Dec04Frontier2400/LowKeys'))
    from Donors import compute_factors
    from sympy import isprime, primerange, divisors, cyclotomic_poly, factorint
    root = D.parents[1]
    labels = set(primerange(3,10000))
    for path in root.rglob('*.json'):
        def visit(x):
            if type(x) is dict:
                if type(x.get('roots')) is list:
                    labels.update(q for q in x['roots'] if type(q) is int and q>2)
                if type(x.get('owners')) is list:
                    labels.update(q for e in x['owners'] if type(e) is list for q in e if type(q) is int and q>2)
                for v in x.values(): visit(v)
            elif type(x) is list:
                for v in x: visit(v)
        if path.stat().st_size <= 3_000_000:
            visit(json.loads(path.read_bytes()))
    # These ECM discovery hints are not taken on trust, even here.
    labels.update({1021832505893, 507211869799534351,
        11022268665939614099441037995360729311865940236251698987826328138634719})
    @cache
    def factors(q,e):
        s=C.sigma(q,e)
        out={p for p in labels if s%p==0}
        if q.bit_length()*e<=args.bits:
            try:
                out.update(compute_factors(q,e,args.limit))
            except (FileNotFoundError,ValueError):
                for d in divisors(e+1):
                    if d==1: continue
                    n=int(cyclotomic_poly(d,q))
                    for p in out:
                        while n%p==0:n//=p
                    if n>1:
                        try: out.update(int(p) for p in factorint(n,limit=args.limit,use_ecm=False) if p>2 and isprime(p))
                        except ValueError: pass
        return out
    rows = SCOPES[args.case] if args.case in SCOPES else [(13,4),(30941,int(args.case))]
    st=C.State(rows)
    start=monotonic()
    roots=sorted(({p for q,e in rows for p in factors(q,e)} | {p for p in labels if st.D%p==0})-set(st.rows)-set(st.bad)-{2})
    roots=[p for p in roots if st.D%p==0 and isprime(p)]
    ed=[]; seen=set(st.rows)|set(st.bad)|{2}|set(roots); tried=set(); best=None
    for i in range(100):
        forest=C.Forest(st,roots,ed,args.head,record=True)
        v,arg=forest.lower(); floor=len(str(v))-1
        if best is None or v>best[0]:
            best=v,{'roots':roots[:],'owners':ed[:],'head':args.head}
        print(i,floor,v>B,len(roots),len(ed),flush=True)
        if v>B or monotonic()-start>=args.seconds: break
        added=0
        for q,e,w in forest.witness(arg):
            if w<2 or (q,e) in tried:continue
            if monotonic()-start>=args.seconds: break
            tried.add((q,e))
            for p in sorted(factors(q,e)-seen):
                if not isprime(p): continue
                if st.D%p==0: roots.append(p)
                else: ed.append([p,q])
                seen.add(p);added+=1
        if not added: break
    result={'key':[13,4],'rows':rows,'best_floor':len(str(best[0]))-1,'strict_hint':best[0]>B,'candidate':best[1]}
    if best[0]>B:
        (HERE/f'AlternativeCandidate{args.case}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='ascii')
    print('BEST',result['best_floor'],result['strict_hint'],flush=True)


if __name__=='__main__': main()
