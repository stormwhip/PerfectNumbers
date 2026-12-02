"""Exclude the three Euler exponent-61 boundary values by disjoint net price."""
import sys
import json
from hashlib import sha256
from fractions import Fraction
from math import gcd, prod
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyOrigin85 import prime, forbidden_lengths
from VerifyOrigin29 import verify as verify29
from VerifyOriginCap import verify as verify_cap

P,S=31,3229
B=10**2400
X=P**268*S**102
A=(P**269-1)//(30*S)
C=(S**103-1)//3228
D=A*C
Y=P**268*S**101


def value(n,p):
    assert n>0
    j=0
    while n%p==0:n//=p;j+=1
    return j


def net(r,minimum,bans):
    orders=[next(o for o in range(1,p) if pow(r,o,p)==1) for p in (P,S)]
    ints=[value(r**o-1,p) if o>1 else 0 for p,o in zip((P,S),orders)]
    bad=forbidden_lengths(r)
    if 13 in bans:
        o=13 if r%13==1 else next(o for o in range(1,13) if pow(r,o,13)==1)
        bad=(*bad,o)
    best=None; wh=None
    assert 3**5099>B
    for h in range(2,5099,2):
        w=r**h
        if w>B:break
        if h<minimum or any((h+1)%o==0 for o in bad):continue
        m=prod(p**(u+value(h+1,p)) for p,o,u in zip((P,S),orders,ints) if (h+1)%o==0)
        if m==1 and best is not None and w**20>=best:continue
        cand=Fraction(w**20,m**39)
        if best is None or cand<best:best,wh=cand,h
    assert best is not None and best>=1
    return best,wh


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    root=H.parents[1]; theory=root/'Research/DualKeyBreakthrough2400/Theory'
    assert verify_cap(theory)==(61,[5,29,53]); assert verify29()[1]==[1,33,37,61]
    sys.path.insert(0,str(theory)); from RealAxis import banks,getk
    losses=(getk(banks(39,20),268,101)+15)//16
    assert losses==297
    cases={
        5:((3,2),(1303,2),(1861,2),(21207101,2),(28086211607,2),(625552508473588471,2)),
        # For q=29, q+1 forces both 3 and 5. VerifyOrigin29 separately
        # checks the abundance/ban argument forcing v3>=6, 13 absent.
        29:((3,6),(36767,2),(3697433,2)),
        53:((3,2),(5953,2),(94619539387,2)),
    }
    earlier=(theory/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(earlier).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    tab=json.loads(earlier)
    assert tab['large_q_cut']==57 and [int(q) for q,r in tab['small_q_live'].items() if 57 in r]==[5,17,29,53,73,89]
    # q=17 and q=29 at exponent 57 are excluded by the inherited
    # pinned Fermat-pricing table and independent abundance proof, respectively.
    low={
        5:((3,2),(59,2),(35671,2),(5096867,2),(6090817323763,2),(22125996444329,2)),
        53:((3,2),(59,2),(1451,2),(122323,2),(1312657,2),(490892861,2),(5413724873,2)),
        73:((37,2),(59,2),(523,2),(20011,2)),
        89:((3,2),(59,2)),
    }
    for (alpha,q),atoms in {**{(61,q):v for q,v in cases.items()},**{(57,q):v for q,v in low.items()}}.items():
        assert prime(q) and gcd(X*D,q)==1
        sig=(q**(alpha+1)-1)//(q-1); assert gcd(sig,P*S)==1
        assert sig%prod(r for r,a in atoms)==0
        assert len(atoms)==len({r for r,a in atoms}) and all(prime(r) and gcd(r,X*D*q*7*11*19)==1 for r,a in atoms)
        nets=[net(r,a,{13} if q==29 else set()) for r,a in atoms]
        prem=prod(c for c,h in nets)
        # Raise the mass inequality to lcm(12,20)=60. Ordinary price U
        # still bounds the remaining ordinary rows after these bases are removed.
        numerator=X**60*D**5*q**(alpha*60)*Y**117*prem.numerator**3
        denominator=2**(3*losses)*prem.denominator**3
        assert numerator>B**60*denominator
        z=numerator//denominator
        print('PASS Euler alpha',alpha,'base',q,'floor',(len(str(z))-1)//60,'minimizing branch exponents',[h for c,h in nets],flush=True)
    # Same inherited large-q supply lemma as AlphaTail.py. Check a
    # fixed strict threshold at each exponent; then use its monotone tail.
    def all_large(alpha,threshold):
        assert X*10**(1000*alpha)>B and 55*alpha>234
        assert X**60*D**5*Y**117*threshold**(55*alpha-234) > (B**60 << (3*losses))*(P*P*S*S*(alpha+1))**117
        return [q for q in range(1001,threshold,4) if prime(q) and gcd((q+1)*q,P*S*7*11*19)==1 and gcd((q**(alpha+1)-1)//(q-1),7*11*19)==1]
    def ordinary_need(q,a,atoms=()):
        sig=(q**(a+1)-1)//(q-1); g=P**value(sig,P)*S**value(sig,S)
        assert Y%g==0 and gcd(q,X*D)==1
        assert sig%prod(atoms)==0 and all(prime(r) and gcd(r,X*D*q*7*11*19)==1 for r in atoms)
        prem=prod(net(r,2,set())[0] for r in atoms)
        num=X**60*D**5*q**(60*a)*(Y//g)**117*prem.numerator**3
        den=(2**(3*losses))*prem.denominator**3
        return num>B**60*den, (len(str(num//den))-1)//60
    def remaining(alpha,threshold):
        small=[int(q) for q,aa in tab['small_q_live'].items() if alpha in aa]
        return [q for q in small+all_large(alpha,threshold) if not ordinary_need(q,alpha)[0]]
    assert not remaining(53,1129)
    assert remaining(49,2109)==[89]
    assert ordinary_need(89,49,(3,131,601,691,701,8101,400291,43151))==(True,2456)
    print('PASS origin exponents 53 and 49; alpha<=45 (origin only).',flush=True)
    raw=remaining(45,4450)
    cert={int(q):tuple(r for r in rr if r!=5) for q,rr in json.loads((H/'Origin45Factors.json').read_bytes()).items()}
    assert set(raw)=={17,29}|set(cert) and len(raw)==20 and set(cert).isdisjoint((17,29))
    # Independent pinned q=17 and q=29 refinements exclude this exponent.
    for q,rr in sorted(cert.items()):
        assert len(rr)==len(set(rr))
        ok,floor=ordinary_need(q,45,rr);assert ok,(q,floor)
        print('PASS origin alpha45 base',q,'floor',floor,flush=True)
    assert not remaining(41,11046)
    print('PASS origin exponents 45 and 41; alpha<=37 (origin only).',flush=True)

if __name__=='__main__':main()
