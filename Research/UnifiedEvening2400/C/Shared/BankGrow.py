"""Grow and freeze the small rerooted strict certificates using bank hints only."""
from Split import *
from collections import defaultdict
from functools import cache
import subprocess,sympy
@cache
def hints(p,h):
    ds=[d for d in sympy.divisors(h+1) if sympy.isprime(d)]; keys=''.join(f'{p} {d}\n' for d in ds)
    cmd=['wsl','--exec','./Research/AstraFinalAfternoon2400/Overnight31Two/Qbank.bin','/home/storm/opn/'];r=subprocess.run(cmd,input=keys,text=True,capture_output=True);out=[]
    for l in r.stdout.splitlines():
        if '=>' in l and 'MISS' not in l:out.extend(int(x) for x in l.split('=>')[1].split())
    return set(out)

def trygrow(label,f):
    d=json.loads((CWD/(label+'.json')).read_bytes());P=d['rows']+[[400067671,f]];v,w=reprice(d,P);bad,ww,roots,ed=w; s=C.State(P,absent=bad);ff=FastForest(s,roots,ed,192,record=True)
    for p in hints(400067671,f):
        if p in ff.V:continue
        assert s.D%p==0
        roots.append(p)
    ff=FastForest(s,roots,ed,192,record=True);checked=set()
    for step in range(40):
        v,m=ff.lower();out=dict(rows=P,roots=roots,owners=ed,bad=bad,head=192,floor=len(str(v))-1);(CWD/f'{label}-{f}.json').write_text(json.dumps(out,separators=(',',':'))); print(label,f,step,len(str(v))-1,flush=True)
        if v>B:return
        add={}
        for p,h,c in ff.witness(m):
            if c<2 or (p,h) in checked:continue
            checked.add((p,h));rest=c
            for q in sorted(hints(p,h)):
                if q in ff.V or q in s.rows or s.D%q==0:continue
                if c%q==0 and sympy.isprime(q):add.setdefault(q,p)
                while rest%q==0:rest//=q
            if rest>2 and rest not in ff.V and rest not in s.rows and s.D%rest and sympy.isprime(rest):add.setdefault(rest,p)
        if not add:return
        for q,p in add.items():ed.append((q,p));ff.add_owner(q,p)
if __name__=='__main__':sys.set_int_max_str_digits(0);trygrow(sys.argv[1],int(sys.argv[2]))
