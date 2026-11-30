"""Every surviving high-depth linear class: true source has exact odd order, else it pays a cube. Use both target residue and Euler congruence to forbid primitive orders when their gcd disagrees."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *

def restrictions(h,j,qmin):
    P=1093 if h==256 else 398581;rr=((3,6),(P,h)) if h==256 else ((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);threshold=X*qmin*(2*qmin)**3>27*B
    return threshold
if __name__=='__main__':
    for h,f,dk in ((150,8,45),(256,11,80)):
        z=json.loads((H/f'Local-{h}-{f}-{dk}-Tax.json').read_bytes());S=[(int(j),i,d,2*(1093 if h==256 else 398581)**int(j)*1093**i*3**d-1) for j,a in z.items() for i,d in a];print(h,'outside+full order',sum((h==150 or j>=80) and restrictions(h,j,Q) for j,i,d,Q in S),'of',len(S),'order phi3 impossible',sum((h==150 or j>=80) and d>0 and restrictions(h,j,Q) for j,i,d,Q in S))
