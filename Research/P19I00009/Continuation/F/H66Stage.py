"""Cold f12/h66 stage: exact height-one Euler and six high exclusions."""
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66High import E,H,HERE,O,P,Q,R,Roles,SPEC,exact_split,part,registry,run,seed


def fixed_euler_one():
    assert __debug__
    hist=HERE.parents[1]/'B'
    reg=registry((hist.parent/'F/H78V4Registry.json',))
    O.owner_registry=lambda:reg
    root=seed(66)
    assert reg(Q) and R.C.valuation(part(R.SECOND[12],67),Q)==R.C.valuation(E.state(root)[2],Q)==1
    spectrum=exact_split(root,P,list(SPEC))
    assert 1 in spectrum['spectrum'] and P%4==1
    rows={**root,P:1};_,_,D=E.state(rows)
    names=Roles.known(rows,D,(Q,405041871821,H))
    value,worst,_,_,gaps=Roles.V.cost(rows,(Roles.T,Roles.S),names,details=True)
    n,d=value.numerator,value.denominator
    assert worst==1 and gaps==[11,65] and d>0 and n>R.B*d
    assert 10**2421*d<=n<10**2422*d
    encoded=f'{n}/{d}'.encode('ascii')
    return dict(scope=[12,66,P,1],method='fixed_euler_exact_rational',closed=True,
                rational_sha256=sha256(encoded).hexdigest(),numerator_digits=len(str(n)),
                denominator_digits=len(str(d)),floor=2421,owners=names,price_strict=True)


def check():
    one=fixed_euler_one();print(json.dumps(one),flush=True)
    high=run();assert high['owner']==P and high['h']==66 and high['f']==12 and not high['whole_cell']
    cut=sorted({1,*high['closed_heights']});remain=sorted(set(SPEC)-set(cut))
    assert cut==[1,25,26,28,29,30,32]
    assert remain==[2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24]
    return dict(f=12,h=66,owner=P,spectrum=SPEC,closed_heights=cut,remaining=remain,whole_cell=False)


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'])
    print(json.dumps(check()),flush=True)
