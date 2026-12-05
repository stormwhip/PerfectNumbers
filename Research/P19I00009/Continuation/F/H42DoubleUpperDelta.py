"""Three additional exact assignments on the h42 double-square axis."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42DoubleTails as D

def check():
    r,s,h,p=D.setup();cut=[13,14,16];assert set(cut)<=set(D.K.H.F.E.split(r,p));leaves=[D.K.Z.close_leaf({**r,p:e},s+[p,e],h) for e in cut];assert all(v['closed'] for v in leaves);return dict(scope=s,owner=p,closed=cut,leaves=leaves)

if __name__=='__main__':print(json.dumps(check()))
