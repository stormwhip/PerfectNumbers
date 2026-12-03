"""Previous, unconditioned K135 establishes an enormous far-Euler lower floor."""
from pathlib import Path
from functools import cache
import sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetGrid import project,internal_min,original_block,P,S,near
from Band import baseline

@cache
def prove(K=135):
    # Deliberately no restricted lattices, internal-only price, future tiers or
    # incremental upper bands. Just the pre-existing near theorem, known far K,
    # both scalar prices and their exact finite CRT windows.
    near();price=project(K,rebated=True);m,live=baseline()
    universe=set(live)|{(i,0) for i in range(269)}|{(0,j) for j in range(102)}
    ext=universe-set(map(tuple,price['large_exterior']))
    minima=[(max(10**8+1,2*P**i*S**j-1),'ext',i,j) for i,j in ext]
    for block in ('A','C'):
        done=set(map(tuple,price['large_'+block]));minima.extend((internal_min(block,i,j),block,i,j) for i,j in universe-done if original_block(block,i,j))
    return min(minima)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--K',type=int,choices=(135,140),default=135);a=p.parse_args()
    expected={135:(79890924390177026491204955133907243098375485968617110618857,'ext',4,15),140:(708333644439752557493870186583107984718829248217380155184573901,'ext',9,14)}
    result=prove(a.K);assert result==expected[a.K];print('PASS predecessor',a.K,result,flush=True)
