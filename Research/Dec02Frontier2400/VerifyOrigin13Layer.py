"""Use the certified 1/8 reserve, near premium and disjoint trees at origin alpha=13."""
from pathlib import Path
import sys,json
from math import gcd,isqrt,prod
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import N,pocklington
from VerifyOrigin61 import B,X,D,P,S,Y,prime,sha256,forbidden_lengths


def sig(r,e):return (r**(e+1)-1)//(r-1)


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    t=H.parent/'DualKeyBreakthrough2400/Theory';sys.path.insert(0,str(t));from RealAxis import banks,getk
    u=(getk(banks(39,20),268,101)+15)//16;assert u==297
    # D is all ordinary once q<=2067008: the roughness floor is 10^11+1.
    F=X**40*D**5*Y**78;G=B**40*2**(2*u);E=520
    assert gcd(P-1,14)==gcd(S-1,14)==2 and gcd(P*S,14)==1
    T=2067009
    assert F*(T-1)**E<=G<F*T**E and T<10**11+1
    # First use an internal-safe q^(7*13/8) bound to prove the rough blocks exterior.
    assert F*(10**11+1)**455>G
    Q=200197;assert F*Q**E*10**720>G
    raw=(t/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,v in json.loads(raw)['small_q_live'].items() if 13 in v];assert len(small)==44
    ban=7*11*19
    rows=small+[q for q in range(1001,Q,4) if gcd(q*(q+1),P*S*ban)==1 and gcd(sig(q,13),ban)==1 and prime(q)]
    assert len(rows)==len(set(rows))==4935
    d=json.loads((H/'Origin13Factors.json').read_bytes());rt=d['roots'];pc=d['cert'];assert rt.keys()=={str(q) for q in rows}
    @cache
    def check(r):pocklington(r,pc.get(str(r),[]));return True
    # Description of a node: prime, first owner-only even exponent, and its
    # explicit affordable branches. Children are themselves loss-accounted.
    def leaf(r):return (r,2,{})
    def ls(*r):return tuple(map(leaf,r))
    trees={
      53:[(778986167,4,{2:ls(606819449156338057)})],
      73:[(149289169177,4,{2:ls(23407099,4017544207189)})],
      89:[(502628805631,6,{2:ls(3884500117171),4:ls(597277801)})],
      101:[(1051113090301,4,{2:ls(896762117676559513)})],
      137:[(152649866251,4,{2:ls(28050310112060293)})],
      149:[(11016462577051,4,{2:ls(1062465138073)})],
      17:[(25646167,6,{2:((219241969146019,4,{2:ls(508476889,1928939647)}),),4:ls(6538083526756180150651)})],
      5:[(19531,10,{2:((127159831,4,{2:ls(763058587)}),),4:ls(191,4760281,32009891),8:ls(347383020697513453)}),
         (449,10,{2:(leaf(97),(2083,8,{6:ls(1222528085591)})),8:ls(238070201203)}),
         (29,6,{2:ls(67),4:ls(732541)})],
    }
    def walk(q,node,seen):
        r,tail,by=node;assert r not in seen and check(r) and gcd(r,X*D*q*ban)==1
        seen.add(r)
        assert tail>=2 and tail%2==0
        legal={e for e in range(2,tail,2) if gcd(sig(r,e),ban)==1}
        assert legal==by.keys(),(r,legal,by.keys())
        w=[N(r,tail)]
        for e,ch in by.items():
            assert ch and sig(r,e)%prod(s[0] for s in ch)==0
            w.append(N(r,e)*prod(walk(q,s,seen) for s in ch))
        return min(w)
    worst_num=None;worst_den=None
    bound=B**40
    for i,q in enumerate(rows,1):
        if i%1000==0:print('checked',i-1,flush=True)
        r=rt[str(q)];s=sig(q,13);assert r and len(r)==len(set(r)) and prime(q) and gcd(q*(q+1),P*S)==gcd(q,X*D)==1
        assert gcd(s,P*S*ban)==1 and s%prod(r)==0
        branch={p:node for node in trees.get(q,[]) for p in [node[0]]};assert branch.keys()<=set(r)
        seen=set(r)-branch.keys()
        assert all(check(p) and gcd(p,X*D*q*ban)==1 for p in r)
        w=prod(walk(q,branch[p],seen) if p in branch else N(p) for p in r)
        n=F*q**E*w.numerator**2;dd=2**(2*u)*w.denominator**2
        assert n>bound*dd,q
        if worst_num is None or n*worst_den<worst_num*dd:worst_num,worst_den=n,dd
    lowest=(len(str(worst_num//worst_den))-1)//40
    print('PASS origin alpha 13; all',len(rows),'bases closed, floor',lowest,'remaining alpha <=9',flush=True)

if __name__=='__main__':main()
