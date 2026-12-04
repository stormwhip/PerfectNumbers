"""Optional WSL factor-bank discovery only. Cache hits or misses; never a proof premise."""
import json,struct,mmap,sys
from pathlib import Path
from math import gcd,isqrt
from functools import cache
here=Path(__file__).resolve().parent
# use shared frozen database as a read-only seed
p=Path('/home/storm/opn');idx=(p/'facts.idx').open('rb'); dat=(p/'facts.dat').open('rb'); ix=mmap.mmap(idx.fileno(),0,access=mmap.ACCESS_READ);entry=struct.Struct('<QQQI4x');mask=2**64-1
@cache
def fetch(q,n):
    a=14695981039346656037;b=1099511628211^0x9e3779b97f4a7c15
    for c in f'{q} {n}'.encode():
        a=((a^c)*1099511628211)&mask;b=((b^c)*0xbf58476d1ce4e5b9)&mask;b^=b>>31
    lo=0;hi=len(ix)//32
    while lo<hi:
        mid=(lo+hi)//2
        if entry.unpack_from(ix,mid*32)[:2]<(a,b):lo=mid+1
        else:hi=mid
    out=[]
    while lo<len(ix)//32:
        h,j,pos,n=entry.unpack_from(ix,lo*32)
        if (h,j)!=(a,b):break
        dat.seek(pos);out+=list(map(int,dat.read(n).split()));lo+=1
    return out

def primes(n):
    t=bytearray(b'\1')*(n+1);t[:2]=b'\0\0'
    for i in range(2,isqrt(n)+1):
        if t[i]:t[i*i::i]=bytes(len(t[i*i::i]))
    return [i for i in range(2,n+1) if t[i]]
ps=primes(15000)
def factors(q,j):
    n=(q**(j+1)-1)//(q-1);H=set(a for e in range(2,j+2) if (j+1)%e==0 for a in fetch(q,e) if a>1 and n%a==0);H.update(a for a in ps if n%a==0)
    for a in sorted(H):
        while n%a==0:n//=a
    if n>1:H.add(n)
    return sorted(H-{2})
if __name__=='__main__':
    queries=json.loads((here/'Queries.json').read_text());
    for name in ('SplitHints.json','DeepHints.json'):
        if (here/name).exists():queries+=json.loads((here/name).read_text())
    path=here/'Bank.json';out=json.loads(path.read_text()) if path.exists() else {}
    for q,j in queries:
        k=f'{q} {j}';
        if k not in out:out[k]=factors(q,j)
    path.write_text(json.dumps(out,separators=(',',':')));print('bank records',len(out),flush=True)
