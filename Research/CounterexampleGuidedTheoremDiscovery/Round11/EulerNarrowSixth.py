"""Exact sixth screen for the final fifth height 18 on the fixed-Euler branch."""
import argparse
import sys
from EulerNarrow import HERE,C,setup,derive,child_domain,build,read,store,grow,factor,score


def main(a):
    rr,b,_=setup(2,16); fifth,_=child_domain(rr,b,563514557); rows=fifth['18']; b,l=derive(rows,b); assert not l['reason']
    q=2551; assert C.pc.prime64(q) and C.State(rows,absent=b[1:]).D%q==0
    ds,tail=child_domain(rows,b,q); assert len(ds)==69 and tail==394
    prior=read(HERE/'EulerNarrowH2K16Split.json')['cases']['18']['forest']
    t=build(); path=HERE/'EulerNarrowSixth.json'; out=read(path) if path.exists() else {'pivot':q,'tail':tail,'domain':list(map(int,ds)),'cases':{}}
    assert (out['pivot'],out['tail'],out['domain'])==(q,tail,list(map(int,ds)))
    for k,r in ds.items():
        if a.only and int(k) not in a.only:continue
        bb,loc=derive(r,b); old=out['cases'].get(k,{})
        if loc['reason'] or old.get('strict_hint'):continue
        forest=old.get('forest',prior)
        if old and a.witnesses:
            _,f,mark=score(C.State(r,absent=bb[1:]),forest,True)
            v=sorted((x for x in f.witness(mark) if x[2]>1),key=lambda x:-x[2])
            for p,e,c in [(*r[-1],C.sigma(*r[-1])),*v[:a.witnesses]]:
                hits=factor(t,p,e,c,12,85000)
                if hits:
                    ky=f'{p},{e}'; t.factbook[ky]=sorted(set(t.factbook.get(ky,()))|hits)
        item=grow(t,r,bb,forest,a.seconds);out['cases'][k]=item;store(path,out)
        print(k,item['floor'],item['strict_hint'],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0); p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seconds',type=int,default=3);p.add_argument('--only',type=int,nargs='*')
    p.add_argument('--witnesses',type=int,default=0);main(p.parse_args())
