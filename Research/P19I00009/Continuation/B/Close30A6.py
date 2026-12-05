"""Cold h30 A6 final Q2/K2 via full exact square sigma product."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,Q,QF,KF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,6];q=Q[6];k=max(QF[6,2]);r={**setup(),A:6,q:2}
    assert B.R.C.valuation(B.E.state(r)[2],k)==1 and B.E.split(r,k)==[1,2,4,5,6]
    assert prod(KF[6,2,2])==B.R.C.sigma(k,2)
    z=run(6,'TSK',qe=2,ke=2);assert z['floor']==2609 and z['pairs']==[0,0] and z['qcuts']==3
    emit(z,[*s,q,2,k,2]);return dict(scope=s,whole_closed=False,closed=True,final_scope=z['scope'],remaining=[1,2,12],prior_required='Part30A6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
