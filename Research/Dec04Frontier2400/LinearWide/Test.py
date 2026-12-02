"""Independent endpoint and modular prefilter controls for the linear wide band."""
import argparse
from math import gcd
from pathlib import Path
from subprocess import run
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Replay import BANDS, EXPONENTS, FACTORS, BEFORE, P, S, MIN, census, prior
from OrderSlit import small
from OrderProof import blocked


def control(scanner):
    old,_=prior()
    all_cases=set()
    for (lo,hi,expected),e,f in zip(BANDS,EXPONENTS,FACTORS,strict=True):
        Q=f*10**e
        cases=census(lo,hi,Q)
        assert len(cases)==expected and not (old|all_cases)&set(cases)
        all_cases.update(cases)
        for i,j in cases:
            m=P**i*S**j
            old_half=((BEFORE+1)//(2*m)-1)//2
            assert lo<=old_half<hi
            assert MIN<=2*m-1 and 4001<=((Q//(2*m))-1)//2
            kmax=Q//(2*m)
            assert 2*m*kmax-1<Q<=2*m*(kmax+1)-1
    assert len(all_cases)==282
    boundary=2*P**212*S**72*95521-1
    assert not blocked(boundary,32) and blocked(boundary)
    g=pow(37,(boundary-1)//87,boundary)
    assert pow(g,87,boundary)==1 and pow(g,29,boundary)!=1 and pow(g,3,boundary)!=1
    if scanner:
        chosen=sorted(all_cases)[::8]
        for n,(i,j) in enumerate(chosen):
            m=P**i*S**j
            end=2049+137*n
            expected=[]
            for k in range(1,end+1,2):
                if gcd(k,7*11*19*P*S)>1:
                    continue
                q=2*m*k-1
                if all(q%v for v in small) and pow(2,q-1,q)==1:
                    expected.append(str(k))
            actual=run([str(scanner),str(m),str(end)],capture_output=True,text=True,check=True).stdout.splitlines()
            assert actual==expected+[f'COMPLETE {end}']
        print('PASS',len(chosen),'source-built scanner controls against stdlib')
    print('PASS complete disjoint endpoint census',len(all_cases))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scanner',type=Path)
    a=p.parse_args()
    control(a.scanner.resolve(strict=True) if a.scanner else None)
