"""Recompute exact mask frontiers and integer counts; no factoring or external modules."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Divisors import divisors
from math import gcd

def run():
    # Small exhaustive checks include endpoint and interior solutions of all types.
    for n in range(2,100):
        for s in range(2,14):
            if gcd(n,s)!=1: continue
            for r in range(1,s):
                if gcd(r,s)==1:
                    assert divisors(n,s,r)==[d for d in range(r,n+1,s) if n%d==0]
    A=(31**269-1)//30//3229; C=(3229**103-1)//3228
    assert (31**269-1)//30==3229*A and gcd(A,C)==1
    results={}
    for Z,l,imax,key in [(A,269,0,'A'),(C,103,268,'C')]:
        frontier=[]; stats=[]; prev=imax+1
        for j in range(102):
            for i in range(prev+1):
                if i>imax: break
                m=31**i*3229**j; s=4*l*m
                if s**3<=Z: continue
                if i<prev:
                    # q=1 mod 4*l and q=-1 mod m.
                    r=(1+4*l*((-2*pow(4*l,-1,m))%m))%s
                    ds=divisors(Z,s,r,stats)
                    assert ds==[],(key,i,j,ds)
                    frontier.append([i,j]); prev=i
                break
            if not prev: break
        coords=[(i,j) for i in range(imax+1) for j in range(102) if any(i>=a and j>=b for a,b in frontier)]
        results[key]=dict(frontier=frontier,removed_positions=len(coords),dyadic_boxes=sum(k for k,v in stats),linear_values=sum(v for k,v in stats),empty_complete_tables=len(frontier),beyond_BCR=sum(j<30 for i,j in coords) if key=='C' else None)
    return results
if __name__=='__main__':
    assert __debug__
    print(json.dumps(run(),indent=2))
