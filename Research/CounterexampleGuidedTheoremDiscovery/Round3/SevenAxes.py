"""Rank known forced pivots by exact compatible-domain size; no pruning claims."""
import argparse
from pathlib import Path
import sys
from SevenSearch import C,HERE,OPEN,Q,child_domain,read,store
from sympy import isprime


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trials',type=Path,nargs='+')
    p.add_argument('--budget',type=int,default=12,help='largest known forced roots to enumerate per first')
    a=p.parse_args(); roots={}
    for fp in a.trials:
        for f,r in read(fp)['records'].items():
            if int(f) in OPEN and 'direct' in r:
                roots.setdefault(f,set()).update(r['direct']['forest']['roots'])
    out={}
    for f,support in sorted(roots.items(),key=lambda x:int(x[0])):
        rr=[(7,24),(Q,int(f))]; st=C.State(rr)
        out[f]=[]
        for z in sorted(support,reverse=True)[:a.budget]:
            assert z not in st.rows and z not in st.bad and st.D%z==0 and isprime(z)
            ds,tail=child_domain(rr,(19,),z)
            out[f].append({'p':z,'tail':tail,'domain':list(map(int,ds))})
        out[f].sort(key=lambda row:(len(row['domain']),-row['p']))
        print(f,[(c['p'],len(c['domain'])) for c in out[f][:3]],flush=True)
    store(HERE/'SevenAxes.json',out)


if __name__=='__main__':
    main()
