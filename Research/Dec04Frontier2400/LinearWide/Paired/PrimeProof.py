"""Offline, strictly descending Pocklington trees for new satellite primes."""
import json
from functools import cache
from pathlib import Path
from math import prod,gcd
HERE=Path(__file__).resolve().parent

@cache
def rules():
    f=HERE/'PrimeProof.json'
    return {int(k):rows for k,rows in json.loads(f.read_bytes()).items()} if f.exists() else {}

def tree(n,base):
    if base(n):return True
    if n not in rules():return False
    rows=rules()[n]
    if len({p for p,e,a in rows})!=len(rows) or not all(1<p<n and e>0 and 1<a<n and tree(p,base) for p,e,a in rows):return False
    f=prod(p**e for p,e,a in rows)
    return (n-1)%f==0 and f*f>n and all(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1 for p,e,a in rows)
