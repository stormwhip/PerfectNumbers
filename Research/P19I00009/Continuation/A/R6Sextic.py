"""Precise closure attempt for the doubly quadratic suffix of height 6."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6Finish as F
Q=79386831250577952241531071071561125585071813708889

def check():
 F.BOOK2[Q]=(1134148488621284409691685847581,);F.BOOK2[1134148488621284409691685847581]=(49142879,353402551373);F.H2=(*F.H2,Q,44029)
 r,s,ax=F.init();r.update({F.P:6,F.W:2,F.G:2});s=s+[F.P,6,F.W,2,F.G,2];assert F.R.C.sigma(F.G,2)==3*44029*Q
 return F.walk(r,s,Q)
if __name__=='__main__':print(json.dumps(check()))
