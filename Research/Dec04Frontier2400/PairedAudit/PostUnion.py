"""Reconstruct exact highest post-Euler coordinate census at its frozen lower and upper bounds."""
import sys,json
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Domains import r31;from JoinLocations import ranges
G=H.parent/'LinearWide';load=lambda p:json.loads(p.read_bytes());expand=lambda d:{(int(i),j) for i,xs in d.items() for a,b in xs for j in range(a,b+1)}

def run(k=160,exp=518):
 b=expand(r31()['positive_q537_j_runs']);p=load(G/f'Paired/Post{k}.json');s=expand(p['remaining_positive']);axes=expand(p['remaining_axes']);assert len(s)==p['after_positive'] and s<=b and all(i*j==0 for i,j in axes);full=set()
 for n in (536,535,exp):
  row=load(G/(f'Paired{n}.json' if n>=535 else f'PairedUpper{n}.json'));d=set(map(tuple,row.get('direct',[])));fs={tuple(t['ij']) for t in row['rows']};rest=b-full;assert d=={(i,j) for i,j in rest if 2*31**i*3229**j-1>=10**n};assert fs=={(i,j) for i,j in rest-d if 1<=10**n//(2*31**i*3229**j)<=10**6};full|=fs|d
 extra=full&s;left=s-extra;print('PASS union',k,exp,len(full),len(extra),len(left),len(axes),flush=True);return dict(positive=len(left),axes=len(axes),high=len(full),direct_from_post=len(extra),positive_runs=ranges(left),axis_runs=ranges(axes))
if __name__=='__main__':print(json.dumps(run(*map(int,sys.argv[1:]))))
