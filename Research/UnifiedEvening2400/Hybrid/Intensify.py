"""Budgeted factor hints for minimizing witnesses. Offline proof never uses network."""
import sys,json,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'B'));from Hunt import more as discover
sys.path.insert(0,str(H))
from Grow31 import C,FastForest,B,O
from StateSearch import Q,U,T
@cache
def query(z,h,c):return discover((z,h,c))[1]

def run(file,steps):
    d=json.loads(file.read_bytes());s=C.State([tuple(v) for v in d['rows']],absent=d.get('bad') or []);baseedges=[]
    if 'inherit' in d:baseedges=json.loads((O/'Work'/d['inherit']).read_bytes())['owners']
    d['head']=max(d['head'],192);ff=FastForest(s,d['roots'],baseedges+d['owners'],d['head'],record=True);seen=set()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i in range(steps):
            v,m=ff.lower();floor=len(str(v))-1;d['floor']=floor;file.write_text(json.dumps(d,separators=(',',':'))+'\n');print(file.name[-16:],i,floor,len(d['owners']),flush=True)
            if v>B:return
            wit=list(ff.witness(m));args=[u for u in wit if u[2]>2 and u not in seen];seen.update(args);added=0
            for (z,h,c),fs in zip(args,pool.map(lambda v:query(*v),args)):
                for q in fs:
                    if 2<q and c%q==0 and q not in ff.V and q not in s.rows and q not in s.bad and s.D%q:
                        ff.add_owner(q,z);d['owners'].append([q,z]);added+=1
            if not added:
                print('stalled at',[(str(z)[:16],h,len(str(c))) for z,h,c in wit if c>1 or c==0],flush=True);return
if __name__=='__main__':
    sys.set_int_max_str_digits(0);rows=sys.argv[1:];dr=H/'Intense';dr.mkdir(exist_ok=True)
    for arg in rows:
        typ,a=arg.split(':');n=int(a)
        if typ=='31':
            orig=json.loads((O/'Work'/f'Best{n}.json').read_bytes());old=H/f'Grow{n}.json';seed=json.loads(old.read_bytes()) if old.exists() else {'add':[]};d={'inherit':f'Best{n}.json','roots':orig['roots'],'owners':seed['add'],'head':orig['head'],'rows':[(31,2),(331,n)]}
        elif typ=='whole':
            d=json.loads((H/f'Tree276-{n}.json').read_bytes());d['rows']=[(19,276),(T,n)]
        else:
            f=16 if typ=='Q' else 28;b=Q if f==16 else U;d=json.loads((H/'Scratch'/f'{f}-{b}-{n}.json').read_bytes())
        file=dr/(arg.replace(':','-')+'.json');
        if not file.exists():file.write_text(json.dumps(d,separators=(',',':')))
        run(file,200)
