"""Complete middle cyclotomic outputs of the h42 primary-square residual."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K
FS={8:(3,3,19,127,139,439,4789,679219,11514856938241,16519211675299,173749434357921687466571920365878426839972751659109162592895676197),10:(61007,936233,6660150414259,224335360273592183536229,5767478229409964231887953368810948797271028523912077814313849405250829799212633056198786361),12:(79,131,157,3121,1692063959,13101466092230036124683,15126175623146726130996362468617550652430157931272204423030778695235783655072257727677444222682449216513968380083795154685261)}


def check(e):
    K.H.setup();r=K.seed(42);p=K.H.F.P;assert 2 in K.H.F.E.split(r,p);r[p]=2
    fs=(3,7,31,1747,124021,58777774029199);q=fs[-1];assert prod(fs)==K.H.F.R.C.sigma(p,2) and e in K.H.F.E.split(r,q);r[q]=e
    old=K.H.O.owner_registry();ec=K.H.registry((HERE/'H42SquareMiddlePrimes.json',));K.H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    ff=FS[e];t=ff[-1];assert prod(ff)==K.H.F.R.C.sigma(q,e) and all(K.H.O.owner_registry()(v) for v in (*fs,*ff));s=[12,42,p,2,q,e];h=(*K.H.F.HINTS,*fs,*ff)
    ax=K.Z.exact_split(r,t,K.H.F.E.split(r,t));kids=[K.Z.close_leaf({**r,t:j},s+[t,j],h) for j in ax['spectrum']];assert all(v['closed'] for v in kids)
    return dict(scope=s,split=ax,leaves=kids,closed=True)


if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
