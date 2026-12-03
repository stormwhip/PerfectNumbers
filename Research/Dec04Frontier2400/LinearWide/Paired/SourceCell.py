"""Exact whole-cell lower frontier via all unique supplier classes and square CRTs."""
import sys,argparse,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from FixedEuler import candidates
from EmitterOrder import scan,P,S
from CubicSupplier import allowed
from ExteriorSquare import possible

def failure(q,m,seven=False):
    # All possible nonsquare suppliers in the two large classes, and every
    # small supplier. Then put back exactly the two removed square classes.
    non=scan(q,m,75,85,150,True,True,nielsen=True,seven=seven)
    if non:return 'higher/small',sorted(non)
    if allowed(q,m,150,seven=seven):return 'internal-square',None
    yes,why=possible(q,m,85,seven=seven)
    if yes:return 'exterior-square',why
    return None

def cell(i,j,K=150,seven=False):
    m=P**i*S**j;rows=[]
    for k,q,cap in candidates(i,j,K,seven,limit=150001):
        w=failure(q,m,seven)
        if w:return None,(k,w)
        rows.append(k)
    return [i,j,rows],None
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('coordinates',nargs='*');p.add_argument('--seven',action='store_true');p.add_argument('--compare',type=Path);a=p.parse_args();scopes=[tuple(map(int,t.split(',')))for t in a.coordinates];record=[]
    if a.compare:
        data=json.loads(a.compare.read_bytes());scopes=[(i,j)for i,j,_ in data]
    for i,j in scopes:
        z,w=cell(i,j,seven=a.seven);print('CLOSED' if z is not None else 'OPEN',i,j,z,w,flush=True)
        if z is not None:record.append(z)
    if a.compare and record!=data:raise ValueError('whole supplier-cell discrepancy')
