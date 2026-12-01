"""Close the final doubly-positive exponent-9 coordinate after the 1/8 reserve."""
from pathlib import Path
import sys,json
from math import isqrt,gcd,prod
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyOrigin61 import net,prime
sys.path.insert(0,str(H.parent/'DualKeyBreakthrough2400/Theory'))
import ReserveGrid as v


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    d=json.loads((H/'Reserve8Coverage.json').read_bytes());left={a:r for a,r in v.run(8,18)['remaining_by_alpha'].items() if r}
    assert left==d['dual_positive_high_alpha'] and left['9']==[[1,1]]
    p,s=v.p,v.s;m=p*s
    u=(v.getk(v.improved(),267,100)+15)//16;assert u==237
    F=v.B**40*2**(2*u)//(v.X**40*(v.Y//m)**78)
    # The internal/exterior union uses the very same two reserve cases as ReserveGrid.
    def hi(tax):
        z=F//tax**40
        return min(v.root(z//v.A**5,360),v.root(z//v.D**5,315))
    assert hi(10**42)==1642545<10**8+1
    assert 2*m-1==200197 and hi(10**18)==1832889673
    # Below the inherited roughness floor, Euler cannot be in either rough block;
    # consequently the full exterior bill obtains regardless of exterior emitter location.
    assert 10**8<10**11+1 and v.root((F//10**720)//v.D**5,360)==127421960
    kept=[]
    for k in range(1,(10**8+1)//(2*m)+1,2):
        if gcd(k,7*11*19*m)>1:continue
        q=2*m*k-1
        e=(q**10-1)//(q-1)
        if gcd(e,7*11*19)>1:continue
        if any(q%t==0 for t in range(2,isqrt(q)+1)):continue
        assert e%p**2 and e%s**2 and e%m==0
        kept.append(q)
    assert kept==[21821581]
    q=kept[0];z=(q**10-1)//(q-1)
    atoms=(109,163481,780191,4841381)
    assert len(atoms)==len(set(atoms)) and z%prod(atoms)==0
    assert all(prime(r) and gcd(r,v.X*v.D*q*7*11*19)==1 for r in atoms)
    premium=prod(net(r,2,set())[0] for r in atoms)
    # The inherited 10^18 tax was used only to cut the window. Do not add it
    # again, because the exact prime charges here could include its contributors.
    num=v.X**40*v.D**5*q**360*(v.Y//m)**78*premium.numerator**2
    den=2**(2*u)*premium.denominator**2
    assert num>v.B**40*den
    print('PASS unique alpha=9 dual-positive coordinate; strict floor',(len(str(num//den))-1)//40,flush=True)

if __name__=='__main__':main()
