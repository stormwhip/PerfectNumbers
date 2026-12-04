"""Fixed Euler f18 h9: factor output and pay all resulting ordinary roles."""
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H32Preflight import R,T,S,O
from Survey import state,floor
from ManyTargets import cost
from ExactState import split

FACTORS={2:1,5:2,11:1,191:1,491:1,3571:1,4241:1,12611:1,13299301:1,3387025885365091:1}

def run(high=False,child2=False):
    assert __debug__
    fixed={19:30,T:18,S:9}; known=tuple(p for p in FACTORS if p!=2)
    reg=O.owner_registry(); assert all(reg(p) for p in (*fixed,*known))
    assert prod(p**e for p,e in FACTORS.items())==R.C.sigma(S,9)
    assert R.C.sigma(19,30)==T and R.C.sigma(T,18)%S==0
    X,output,D=state(fixed)
    assert all(D%p==0 for p in known)
    p=3387025885365091
    if high or child2:
        sys.path.insert(0,str(HERE/'C'))
        from FixedEuler import calc
        assert 3 in calc(9)['absent_bases']
    if child2:
        from BigPrime import PrimeRegistry
        q=568452720288052224712365433
        proof=PrimeRegistry(json.loads((HERE/'H9F18Registry.json').read_bytes()))
        sigma=R.C.sigma(p,2)
        assert proof(q) and all(reg(r) for r in (3,7,31)) and 3*7*31**2*q==sigma
        assert sigma%3==0
        return {'scope':[18,9,p,2],'absent_prime':3,'sigma_forces_absent_prime':True,'closed':True}
    if high:
        domain=split(fixed,p); cuts={}
        assert set(domain)==set(range(2,29,2))
        forbidden={e for e in domain if R.C.sigma(p,e)%3==0}
        assert forbidden=={2,8,14,20,26}
        for e in (28,):
            c=cost({**fixed,p:e},(T,S),tuple(r for r in known if r!=p))
            assert c is not None and c[0]>R.B
            cuts[e]=floor(c[0])
        return {'scope':[18,9], 'owner':p,'size_excluded':cuts,'ban3_excluded':sorted(forbidden),
                'remaining':sorted(set(domain)-cuts.keys()-forbidden)}
    pay=cost(fixed,(T,S),known)[0]
    return {'scope':[18,9], 'facts':FACTORS,'fixed_ordinary_lower_floor':floor(pay),'closed':pay>R.B}

if __name__=='__main__':
    print(json.dumps(run('--high' in sys.argv,'--child2' in sys.argv),sort_keys=True))
