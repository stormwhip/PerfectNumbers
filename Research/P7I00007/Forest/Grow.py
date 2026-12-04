"""Heuristic discovery only (SymPy); replay does not trust its factorizations."""
import json, sys
from functools import cache
from pathlib import Path
from math import prod,log10,gcd
from sympy import factorint,isprime,primerange
H=Path(__file__).resolve().parent
R=H.parents[1]; P=4534166740403; sat=1657512883366138664291
A=(P**59-1)//(P-1)//sat
D=json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes())
roots=(419,sat); owner={}; ch={}; nodes=set(roots); archived={int(c):int(z) for c,z in D['owners']}
def add(z,c):
    if c in nodes or c in (2,7,19,P) or A%c==0 or pow(c,247,P)==1 or c>=2*P**51-1:return
    nodes.add(c);owner[c]=z;ch.setdefault(z,[]).append(c)
def donor(z):
    for c,p in archived.items():
        if p==z and c not in nodes:
            add(z,c)
            if owner.get(c)==z:donor(c)
donor(419)
@cache
def sig(z,k):return (z**(k+1)-1)//(z-1)
@cache
def calc(z):
    best=10**400;pick=None
    for k in range(2,2002,2):
        if z**k>=best:break
        s=sig(z,k)
        if s%19==0:continue
        used=[c for c in ch.get(z,[]) if s%c==0];v=z**k*prod(calc(c)[0] for c in used)
        if v<best:best,pick=v,(k,used)
    return best,pick
seen=set();chains={};pock={};bookfile=H/'Grown.json'; bk=D['ecpp']; reg=json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']
def prove(c):
    if c<2**64 or str(c) in bk or str(c) in reg or c in pock:return True
    if c.bit_length()>1200:return False
    ff=factorint(c-1) if c.bit_length()<310 else factorint(c-1,limit=3000); fs=[(int(q),int(m)) for q,m in ff.items() if isprime(q) and prove(int(q))]; F=prod(q**m for q,m in fs)
    if F**2<=c:return False
    rows=[]
    for q,m in fs:
        for a in range(2,100):
            if pow(a,c-1,c)==1 and gcd(pow(a,(c-1)//q,c)-1,c)==1:break
        else:return False
        rows.append((q,m,a))
    pock[c]=rows;return True
extras={ (sat,2):[5288318549202682771,398705110304867085721], (419,36):[6897881659,16357689705294748931298930654427896012173369667926524786581884858319209282713591813] }
if bookfile.exists():
    j=json.loads(bookfile.read_bytes());pock={int(c):v for c,v in j['pock'].items()};seen={tuple(x) for x in j['seen']}
    for c,z in j['edges']:add(z,c)
def save():
    bookfile.write_text(json.dumps({'edges':list(owner.items()),'pock':pock,'seen':sorted(seen)},separators=(',',':'))+'\n')
for (z,k),cs in extras.items():
    for c in cs:
        if isprime(c) and prove(c):add(z,c)
save()
for it in range(1000):
    calc.cache_clear(); m=prod(calc(z)[0] for z in roots);print(it,round(log10(m),5),len(nodes),[round(log10(calc(z)[0]),3) for z in roots],flush=True)
    if log10(m)>293:break
    pending=[]
    def visit(z):
        cur=calc(z)[1];
        if cur is None:return
        k,kids=cur
        if (z,k) not in seen:pending.append((z,k))
        for c in kids:visit(c)
    for z in roots:visit(z)
    if not pending:break
    for z,k in pending:
        s=sig(z,k); seen.add((z,k)); factors=factorint(s,limit=6000) if s.bit_length()<2100 else {q:1 for q in primerange(3,80000) if s%q==0}
        for c in sorted(map(int,factors),reverse=True):
            if c not in nodes and isprime(c) and prove(c):add(z,c);donor(c) if c in nodes else None
    save()
