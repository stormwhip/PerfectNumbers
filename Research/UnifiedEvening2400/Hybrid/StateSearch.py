"""Generic fixed-prefix witness growth, with seeds re-rooted at every known forced prime.
Only discovery uses local databases and PARI. No paths or results from discovery
are trusted by the independent stdlib prime/forest replay in StateReplay.py.
"""
from Build276 import H,O,AST,T,B,sp,FastForest,C,factors,bank,sys,json,Path
from functools import cache
from math import prod,gcd
Q=90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529
U=244980869729503357305949
@cache
def extra(z,h):
    rem=(z**(h+1)-1)//(z-1); fs=[]
    while rem%2==0:rem//=2
    for k in sp.divisors(h+1):
        if k==1:continue
        n=int(sp.cyclotomic_poly(k,sp.Symbol('x')).subs(sp.Symbol('x'),z)) if k<65 else rem
        n=gcd(rem,n)
        if n<=1:continue
        for r in (bank(z,k) or [])+factors(n):
            if r>2 and rem%r==0 and sp.isprime(r):
                fs.append(int(r))
                while rem%r==0:rem//=r
    if rem>1 and sp.isprime(rem):fs.append(rem)
    return list(set(fs))

def solve(f,j,base,steps=75):
    rows=[(19,276),(T,f),(base,j)];s=C.State(rows)
    if s.conflict:print('direct rejection',f,j,flush=True);return
    d0=json.loads((H/f'Tree276-{f}.json').read_bytes());dd=H/'Scratch';dd.mkdir(exist_ok=True);file=dd/f'{f}-{base}-{j}.json';d=json.loads(file.read_bytes()) if file.exists() else None
    if not d:
        opts=set(d0['roots'])|{b for b,z in d0['owners']}|set(extra(base,j));roots=sorted(z for z in opts-set(s.rows) if s.D%z==0);seen=set(roots);stack=roots[:];adj={};edges=[]
        for c,z in d0['owners']:adj.setdefault(z,[]).append(c)
        while stack:
            z=stack.pop()
            for c in adj.get(z,[]):
                if c in seen or c in s.rows:continue
                seen.add(c);stack.append(c);edges.append([c,z])
        d={'rows':rows,'roots':roots,'owners':edges,'head':128}
    ff=FastForest(s,d['roots'],d['owners'],d['head'],record=True);used=set()
    for step in range(steps):
        v,m=ff.lower();d['floor']=len(str(v))-1
        if step%10==0 or v>B: print(f,base,j,step,len(d['owners']),d['floor'],flush=True)
        file.write_text(json.dumps(d,separators=(',',':'))+'\n');
        if v>B:return
        new={}
        for z,h,n in ff.witness(m):
            if n<3 or (z,n) in used:continue
            used.add((z,n)); known=[];rem=n
            for x in bank(z,h+1):
                if rem%x==0 and sp.isprime(x):
                    known.append(x)
                    while rem%x==0:rem//=x
            for x in known+factors(rem):
                if x not in ff.V and x not in s.rows and s.D%x:new[x]=z
        if not new:return
        for x,z in new.items():ff.add_owner(x,z);d['owners'].append([x,z])
if __name__=='__main__':
    sys.set_int_max_str_digits(0);f=int(sys.argv[1]);base={'Q':Q,'U':U,'s':1109}[sys.argv[2]]
    for j in map(int,sys.argv[3:]):solve(f,j,base)
