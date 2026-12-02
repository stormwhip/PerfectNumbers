"""Optional lookup in the pre-existing local checkfacts index; no network."""
import struct,sys
from pathlib import Path
P=3349427;N=(P**23-1)//((P-1)*461)
d=Path(sys.argv[1]);mask=2**64-1
for s in ('3349427 23','3349427 46','3349427 69','3349427 92','3349427 115','3349427 138'):
 a=14695981039346656037;b=1099511628211^0x9e3779b97f4a7c15
 for ch in s.encode():a=((a^ch)*1099511628211)&mask;b=((b^ch)*0xbf58476d1ce4e5b9)&mask;b^=b>>31
 f=d/'facts.idx';n=f.stat().st_size//32;low=0;high=n
 with f.open('rb') as fp:
  def row(i):fp.seek(32*i);return struct.unpack('<QQQI4x',fp.read(32))
  while low<high:
   m=(low+high)//2
   if row(m)[:2]<(a,b):low=m+1
   else:high=m
  h,g,o,k=row(low)
 if (h,g)!=(a,b):print(s,'no entry');continue
 with (d/'facts.dat').open('rb') as fp:fp.seek(o);v=fp.read(k).decode();print(s,v)
 for v in v.split():
  if v.isdigit() and 1<int(v)<N and N%int(v)==0:print('NEW FACTOR',v)
