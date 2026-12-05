"""Cold exact local ban of 3 on (7,24):18:g=10, without forest discovery."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round7'))
from AutoAbsence import C,Q,PrimeRegistry,child_domain,domain,require,sigma
from math import prod


def over_two(rows):
    return prod(sigma(p,h) for p,h in rows)>2*prod(p**h for p,h in rows)


def replay():
    require(__debug__,'do not use -O')
    fixture=HERE.parent/'Round4/CompulsoryF18.json'
    pkt=json.loads(fixture.read_bytes())
    require(pkt['key']==[7,24] and pkt['first']==18 and 18 in domain()[0],'incorrect anchor')
    q=pkt['proof']['pivot']; chain={str(q):pkt['ecpp'][str(q)]}
    require(PrimeRegistry(chain)(q) and sigma(Q,18)%q==0,'unverified second pivot')
    ds,tail=child_domain([(7,24),(Q,18)],(19,),q)
    scope=ds['10']; require(sigma(q,10)%(11*23)==0,'missing forced support')
    require(all(C.pc.prime64(p) for p in (3,11,13,23,2551,2801)),'nonprime label')
    require(all(p%4==3 for p in (3,11,23)),'not ordinary')
    forced=[(7,24),(11,2),(23,2)]
    require(over_two([*forced,(3,4)]),'high 3-adic obstruction failed')
    require(sigma(3,2)==13 and over_two([*forced,(3,2),(13,1)]),'low 3-adic obstruction failed')
    cuts={}
    for p in (2551,2801):
        before,a=child_domain(scope,(19,),p); after,b=child_domain(scope,(19,3),p)
        require(after.keys()<=before.keys() and a==b,'mismatched domains')
        cuts[p]={'original':list(map(int,before)),'remaining':list(map(int,after)),
                 'closed':sorted(map(int,before.keys()-after.keys())),'bare_tail':a}
    return {'key':[7,24],'scope':scope,'second_bare_tail':tail,'authenticated_absent':[3],
            'alternative_axes':cuts,'whole_second_closed':False}


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
