"""Brute controls for the lead's RamifiedPrice receiver-19 enumeration."""
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import prime64, sigma, vp


def main(path):
    sys.path.insert(0,str(path))
    import RamifiedPrice as U
    from ManyTargets import small_rows
    assert __debug__
    cap=10**180
    checked=0
    discounted=0
    ramified=0
    for p in (19,23,37):
        for degree in (2,4,6,8,10,12):
            for eu in (False,True):
                found=U.high(p,17,cap,degree,eu)
                for r in range(3,1600,2):
                    if not prime64(r) or eu and r%4!=1:
                        continue
                    for e in range(5 if eu else 2, U.length_cap(cap), 4 if eu else 2):
                        mass=r**e
                        if mass>cap:
                            break
                        if e<degree:
                            continue
                        j=vp(sigma(r,e),p)
                        d=next((d for d in range(1,p) if pow(r,d,p)==1),None)
                        if j:
                            assert d and (e+1)%d==0
                            k=vp(e+1,p)
                            s=vp(r**d-1,p) if d>1 else 0
                            assert j==s+k
                            ramified+=bool(k)
                        if 0<j<=17 and mass<p**(degree*j):
                            assert r in found,(p,degree,eu,r,e,j)
                            discounted+=1
                        checked+=1
    low_checked=low_discounts=0
    for targets in ((19,37), (19,31,43), (19,37,43,61,67,73)):
        gaps=(5,)*len(targets)
        for e in range(2,2*len(targets)):
            found=small_rows(targets,gaps,e,cap)
            for r in range(3,3000,2):
                if not prime64(r) or r**e>cap:
                    continue
                vals=tuple(vp(sigma(r,e),p) for p in targets)
                assert all((e+1)%p for p in targets)
                if all(j<=g for j,g in zip(vals,gaps)) and r**e<prod(p**j for p,j in zip(targets,vals))**2:
                    assert r in found,(targets,r,e,vals)
                    low_discounts+=1
                low_checked+=1
    assert checked and ramified and discounted and low_discounts
    print(dict(high_rows=checked,ramified=ramified,high_discounts=discounted,
               low_rows=low_checked,low_discounts=low_discounts))


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
