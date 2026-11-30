"""Optional offline/online discovery; final replay checks every named prime and edge."""
from pathlib import Path
import sys,json,urllib.request,concurrent.futures
sys.path.insert(0,str(Path(__file__).resolve().parent));from Leaves1148 import *
import sympy as sp
@cache
def fac(n):
    if n<3:return []
    if sp.isprime(n):return [n]
    z={i for i in sp.factorint(n,limit=3000) if sp.isprime(i)}
    if '--local' not in sys.argv and len(str(n))<760:
        try:z|={int(p) for p,e in json.load(urllib.request.urlopen('https://factordb.com/api?query='+str(n),timeout=5))['factors'] if sp.isprime(int(p))}
        except Exception:pass
    return sorted(z)

def main(f,h):
    small={4:(5,41),6:(5279,16633,25229,1427329)} if f==4 else {};b,w,(s,root,edges,ff)=leaf(f,h,extra=small.get(h,()));out=HERE/f'Grow-{f}-{h}.json';extra=json.loads(out.read_bytes())['edges'] if out.exists() else [];seen=set();pool=concurrent.futures.ThreadPoolExecutor(max_workers=8)
    from FastForest import FastForest
    ff=FastForest(s,root,edges+extra,96,record=True)
    for step in range(160):
        v,m=ff.lower();print('STEP',f,h,step,len(str(v))-1,len(extra),flush=True);out.write_text(json.dumps({'f':f,'h':h,'floor':len(str(v))-1,'edges':extra},separators=(',',':'))+'\n',encoding='utf8');
        if v>B:break
        todo=[(z,k,c) for z,k,c in ff.witness(m) if c>2 and (z,k) not in seen];seen.update((z,k) for z,k,c in todo);n=len(extra)
        for (z,k,c),ls in zip(todo,pool.map(fac,[c for z,k,c in todo])):
            for t in ls:
                if t not in ff.V and t not in s.rows and t not in s.bad and s.D%t:extra.append([t,z]);ff.add_owner(t,z)
        if len(extra)==n:break
if __name__=='__main__':sys.set_int_max_str_digits(0);main(*map(int,sys.argv[1:3]))
