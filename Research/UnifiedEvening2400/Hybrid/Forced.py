"""Offline verifier does not trust these public discovery hints.
A known true prime dividing compulsory D is more useful as a root than as a child.
"""
from Intensify import *
from urllib.request import urlopen
import sympy as sp
from functools import cache
from math import gcd
@cache
def commonfacts(n):
    out=[]
    try:
        with urlopen('https://factordb.com/api?query='+str(n),timeout=8) as r:rec=json.load(r)
        for x,a in rec['factors']:
            q=int(x)
            if q>2 and n%q==0 and sp.isprime(q):out.append(q)
    except (OSError,KeyError,ValueError):pass
    return out

def reroot(rows,seed):
    s=C.State(rows);rset=set(seed['roots']);edges=seed['owners'];rset.update(q for q,z in edges if s.D%q==0)
    for b,h in rows:
        n=(b**(h+1)-1)//(b-1);rset.update(commonfacts(n));
        for k in sp.divisors(h+1):
            if k>1 and k!=h+1:rset.update(commonfacts((b**int(k)-1)//(b-1)))
    roots=sorted(q for q in rset if q not in s.rows and s.D%q==0);kids={}
    for q,z in edges:kids.setdefault(z,[]).append(q)
    st=roots[:];seen=set(st);es=[]
    while st:
        z=st.pop()
        for q in kids.get(z,[]):
            if q in seen or q in s.rows or q in s.bad:continue
            seen.add(q);es.append([q,z]);st.append(q)
    return {'rows':rows,'roots':roots,'owners':es,'head':192}
if __name__=='__main__':
    sys.set_int_max_str_digits(0);dr=H/'Intense'
    for name in sys.argv[1:]:
        file=dr/(name+'.json');seed=json.loads(file.read_bytes());rows=list(map(tuple,seed['rows']));
        new=dr/(name+'-refined.json');d=reroot(rows,seed)
        print('rebuild',name,'roots',len(seed['roots']),'->',len(d['roots']),flush=True)
        if not new.exists():new.write_text(json.dumps(d,separators=(',',':')))
        run(new,180)
