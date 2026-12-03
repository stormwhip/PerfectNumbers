"""Source-built independent replay of limited complete order windows; requires the indicated cap theorem."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
from math import gcd,isqrt
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H));from Domains import r31

def rough():
    for z,p,e in (((31**269-1)//(30*3229),31,269),((3229**103-1)//3228,3229,103)):
        assert all(e%k for k in range(2,isqrt(e)+1)) and z%e and z>1 and z%2
        # Any prime divisor other than e has exact order e and is 1 mod 2e.
        assert ((p**e-1)//(p-1))%z==0 and gcd(z,p-1)==1
        assert all(z%d for d in range(2*e+1,10**8+1,2*e))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('exp',type=int,choices=[535,536,537]);parser.add_argument('--workers',type=int,choices=(1,2,3,4),default=2);args=parser.parse_args()
    exp=args.exp; bounds={535:(1,1000000),536:(1,1000000),537:(1000001,1100000)};lo,hi=bounds[exp];rough();source=r31()['positive_q537_j_runs'];todo=[(i,j) for i,rs in source.items() for l,h in rs for j in range(l,h+1) if lo<=10**exp//(2*31**i*3229**j)<=hi and (exp!=535 or 10**536//(2*31**i*3229**j)>1000000)];assert len(todo)=={535:46,536:42,537:4}[exp]
    from concurrent.futures import ThreadPoolExecutor
    with tempfile.TemporaryDirectory(dir=H) as tmp:
        w=Path(tmp);exe=w/'grid';subprocess.run(['g++','-O3','-std=c++17','-Wall','-Wextra','-Werror',str(H/'Window.cpp'),'-lgmpxx','-lgmp','-o',str(exe)],check=True)
        def one(ij):
            i,j=ij;out=subprocess.check_output([exe,str(exp)],input=f'{i} {j}\n',text=True);row=list(map(int,out.split()));assert len(row)==4 and row[:3]==[i,j,10**exp//(2*31**i*3229**j)]
            print(row,flush=True);return row
        with ThreadPoolExecutor(args.workers) as pool:rows=list(pool.map(one,todo))
    if exp in (535,536):
        packet=json.loads((H.parent/f'LinearWide/Paired{exp}.json').read_bytes());assert int(packet['Q'])==10**exp and packet['maximum']==1000000 and packet['rows']==[dict(ij=[i,j],kmax=k,status='excluded',fermat_survivors=n) for i,j,k,n in rows]
    if exp==537:
        packet=json.loads((H.parent/'LinearWide/Paired/Band1100000.json').read_bytes())
        assert packet==dict(before=22193,remaining=22193-len(rows),through=1100000,rows=[dict(ij=[i,j],kmax=k,status='excluded',fermat_survivors=n) for i,j,k,n in rows])
    print(json.dumps(dict(strict_cap=exp,rows=rows,fermat_survivors=sum(r[3] for r in rows),complete=len(rows))))
if __name__=='__main__':main()
