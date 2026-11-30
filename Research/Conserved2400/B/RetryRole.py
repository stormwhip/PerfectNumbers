"""Explore alternate complete outer endpoint certificates without modifying hint packets."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from RobustEnd import *
if __name__=='__main__':
 i,l,t=map(int,sys.argv[1:4]);md=sys.argv[4] if len(sys.argv)>4 else 'new';G=json.loads((HERE/f'Outer{i}.json').read_bytes());c=Model(i,l,md,t);print('new',i,l,t,c.solve(optim=True)[0],c.solve(free=prod(G))[0],flush=True);v=[c.solve(scope=g)[0] for g in G];print('all scopes',i,min(v),[(j,n) for j,n in enumerate(v) if n<=2400],flush=True)
