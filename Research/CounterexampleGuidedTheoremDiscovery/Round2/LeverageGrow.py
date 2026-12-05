"""Discovery-only local forest growth for exact (7,24):66:2:4 children."""
import argparse
import json
from pathlib import Path
import runpy
import sys
from functools import cache

HERE = Path(__file__).resolve().parent
ROOT724 = HERE.parents[1] / 'Dec04Frontier2400' / 'Root724'
K = runpy.run_path(str(ROOT724/'Deep66E4K18'/'Check.py'))
C, B, CHILD = K['C'], K['B'], K['children']
ROWS = [(7,24),(K['Q'],66),(1081537858538993882401847,2),(595311860829152636957,4)]


def main():
    sys.set_int_max_str_digits(0)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('k', type=int, choices=(0,2,4,12,16,18), help='use 0 for the open third-exponent 2 or 6 scope')
    ap.add_argument('--third',type=int,choices=(2,4,6),default=4)
    ap.add_argument('--pivot', type=int)
    ap.add_argument('--only', type=int, nargs='+')
    ap.add_argument('--rounds', type=int, default=9)
    ap.add_argument('--limit', type=int, default=25000)
    ap.add_argument('--bits', type=int, default=1800)
    ap.add_argument('--resume', action='store_true')
    args = ap.parse_args()
    sys.path.insert(0, str(ROOT724.parent/'LowKeys'))
    from sympy import factorint, isprime, primerange
    from Donors import compute_factors
    # Related local forests seed ordinary labels, never assumptions that they are present.
    labels = set(primerange(3, 30000))
    def visit(obj):
        if isinstance(obj, dict):
            labels.update(obj.get('roots', ()))
            labels.update(q for q, _ in obj.get('owners', ()))
            for value in obj.values():
                if isinstance(value, dict):
                    visit(value)
    for p in ROOT724.glob('*/Split*.json'):
        visit(json.loads(p.read_bytes()))
    @cache
    def factors(q,e):
        s = C.sigma(q,e)
        keep = {p for p in labels if s%p==0}
        if q.bit_length()*e <= args.bits:
            try:
                keep.update(compute_factors(q,e,args.limit))
            except FileNotFoundError:
                for p in keep:
                    while s%p == 0:
                        s//=p
                keep.update(int(p) for p in factorint(s,limit=args.limit) if isprime(p))
        return keep
    if (args.third==4)!=(args.k>0):
        ap.error('k is 0 iff the third exponent is 2 or 6')
    if args.third==4:
        rows=ROWS+[(632591,args.k)]
        if args.k == 18:
            rows += [(2551,2)]
    else:
        rows=ROWS[:3]+[(ROWS[-1][0],args.third)]
        if args.third==6:
            rows += [(2551,2)]
    cases = CHILD(rows,(19,),args.pivot)[0] if args.pivot else {'direct':rows}
    if args.only:
        cases={k:v for k,v in cases.items() if int(k) in args.only}
    tag=str(args.k) if args.third==4 else f'E{args.third}'
    dest=HERE/f'LeverageGrow{tag}Pivot{args.pivot}.json'
    records=json.loads(dest.read_bytes()) if args.resume and dest.exists() else {}
    for key, rr in cases.items():
        s=C.State(rr)
        rec=records.get(key, {})
        if rec.get('floor',0)>=2400:
            continue
        roots=set(rec.get('roots',()))
        for q,e in rr:
            roots.update(factors(q,e))
        roots.update(q for q in labels if s.D%q==0)
        roots=sorted(q for q in roots if q not in s.rows and q not in s.bad and q>2 and s.D%q==0)
        owners=rec.get('owners',[])
        seen=set(roots)|{q for q,_ in owners}|set(s.rows)|set(s.bad)|{2}
        examined=set()
        for i in range(args.rounds):
            head=64
            f=C.Forest(s, roots, owners, head, record=True)
            a,q=f.lower()
            floor=len(str(a))-1
            print(args.k,args.pivot,key,i,'floor',floor,'root/edges',len(roots),len(owners),flush=True)
            if floor >= rec.get('floor',0):
                rec={'rows':rr,'floor':floor,'roots':roots[:],'owners':owners[:],'head':head}
                records[key]=rec
                dest.write_text(json.dumps(records,indent=2)+'\n',encoding='ascii')
            if a>B:
                break
            new=[]
            for z,e,w in f.witness(q):
                if w<2 or (z,e) in examined:
                    continue
                examined.add((z,e))
                for p in sorted(factors(z,e)-seen):
                    if s.D%p == 0:
                        # Already installed all straight-line roots, so this is only a safe discovery skip.
                        continue
                    seen.add(p)
                    new.append((p,z))
            if not new:
                break
            owners.extend(list(x) for x in new)


if __name__=='__main__':
    main()
