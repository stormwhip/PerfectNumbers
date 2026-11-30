"""Optional online source of uncertified factor hints; not used in replay."""
import sympy as S,json,urllib.request
from pathlib import Path
H=Path(__file__).resolve().parent
P={}
def rec(n):
    if n<2**32 or str(n) in P:return
    d=S.factorint(n-1,limit=10000);g={}
    for r,v in d.items():
        if S.isprime(r):g[int(r)]=v;continue
        t=json.load(urllib.request.urlopen('https://factordb.com/api?query='+str(r),timeout=12));g.update({int(p):e*v for p,e in t['factors'] if S.isprime(int(p))})
    q=1
    for r,v in sorted(g.items(),reverse=True):
        rec(r);q*=r**v
        if q*q>n:break
    assert q*q>n,(n,g);P[str(n)]=g
for p in (2883384765783861777726991,2477711521657197163380168894425156018102295753477973013604753196523717531):rec(p)
(H/'Pock1148.json').write_text(json.dumps(P,separators=(',',':'))+'\n',encoding='utf8')
