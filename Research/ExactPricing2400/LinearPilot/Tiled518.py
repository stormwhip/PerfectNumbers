"""K190/cutoff518 from the complete Q525 supplier domain. Tiled exact delta, no open interval skipped."""
import json,sys,argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Dual520 as J;D=J.D

def task(t):
    key,l,u=t;ell,c,a=key;assert ell==269
    if c==19:results=D.join_power(D.F.A,ell,a,c,l,u,19,cap=100000000)
    else:results=D.choose((key,l,u),100000000)
    D.need(results.get('excluded') is True and 0<=results['tested']<=results['candidates']<=100000000,'unresolved tile');return dict(key=key,span=[l,u],result=results)

def run(workers):
    parts=J.census(190,518);jobs=[]
    for t in parts:
        if not t['gap']:continue
        l,u=t['gap'];k=t['key'];nt=4 if k[1] in (13,19) else 1;width=(u-l+nt)//nt;rs=[(k,x,min(u,x+width-1)) for x in range(l,u+1,width)];assert rs and rs[0][1]==l and rs[-1][2]==u and all(x[2]+1==y[1] for x,y in zip(rs,rs[1:]));jobs+=rs
    with ProcessPoolExecutor(workers) as pool:res=[];it=pool.map(task,jobs);[(res.append(z),print('tile',z['key'],z['result']['candidates'],flush=True)) for z in it]
    return json.loads(json.dumps(dict(k=190,q=518,parts=parts,tests=res,prior=J.I.pin((H/'Budget170Q525.json').read_bytes().replace(b'\r\n',b'\n')))))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path);p.add_argument('--compare',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args();D.need(__debug__ and bool(a.out)^bool(a.compare),'out/compare');v=run(a.workers)
    if a.out:
        with a.out.open('x',encoding='ascii',newline='\n') as ff:json.dump(v,ff,indent=1);ff.write('\n')
    else:D.need(json.loads(a.compare.read_bytes())==v,'receipt mismatch')
    print('PASS conditional 518',len(v['parts']),len(v['tests']),flush=True)
