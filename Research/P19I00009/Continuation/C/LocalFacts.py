"""Discovery only: exact-key lookup in a local Ochem–Rao factor index."""
from pathlib import Path
import mmap
from struct import Struct

MASK=(1<<64)-1
RECORD=Struct('<QQQI4x')


def key(a,n):
    s=f'{a} {n}'.encode('ascii')
    h,k=14695981039346656037,1099511628211^0x9e3779b97f4a7c15
    for c in s:
        h=((h^c)*1099511628211)&MASK
        k=((k^c)*0xbf58476d1ce4e5b9)&MASK
        k^=k>>31
    return h,k


class Facts:
    def __init__(self, directory):
        directory=Path(directory)
        with (directory/'facts.idx').open('rb') as f:
            self.idx=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        with (directory/'facts.dat').open('rb') as f:
            self.dat=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        assert len(self.idx)%RECORD.size==0

    def lookup(self,a,n):
        kh=key(a,n)
        lo,hi=0,len(self.idx)//RECORD.size
        while lo<hi:
            m=(lo+hi)//2
            if RECORD.unpack_from(self.idx,m*RECORD.size)[:2]<kh:lo=m+1
            else:hi=m
        out=set()
        while lo<len(self.idx)//RECORD.size:
            h,k,o,w=RECORD.unpack_from(self.idx,lo*RECORD.size)
            if (h,k)!=kh:break
            out.update(map(int,self.dat[o:o+w].split()))
            lo+=1
        return out


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('base',type=int)
    p.add_argument('indices',type=int,nargs='+')
    a=p.parse_args()
    f=Facts(a.directory)
    for n in a.indices:print(a.base,n,*sorted(f.lookup(a.base,n)))
