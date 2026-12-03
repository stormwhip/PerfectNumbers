"""Cold replay the bounded h2 factor split and secondary refinement."""
from hashlib import sha256
from math import prod
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'ProofTreeV22'))
from BigPrime import load_registry
from Verify import verify_summary
T=243270318891483838103593381595151809701
Q=1517447385988826624856071573502814124388188817307601190223067900871037679977
U=51097710359200447
A=413072548678119968037270164539724036203
C=596140214398776369195170703414090184896176016975670004579057721761514655872387305576569483369
SEED=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {Q} 2\n'
STAGES=(('Partial.tree.gz','8567aaa1167ec0516964a4837bec45ecbbfb8b2c7a1816f97d1ea7997c349d98',46,
         {3:(2,None),4:(4,None),6:(6,None)}),
        ('Paired.tree.gz','49bbca026b008cd68945d511f67510ab565b4f22e7f8cf7c001c3b17f8431ac1',62,
         {3:(2,None),4:(4,None),8:(6,4),9:(6,6)}),
        ('C6Refined.tree.gz','8d03ef898d62f27583532e490284d2b21efaf820dea6fd5fc7156c545bb18598',1690,
         {3:(2,None),4:(4,None),8:(6,4)}))
C6_DONOR=159824476460538391069820183
TAIL_DONOR=1662437438555294106361


def verify():
    if not __debug__:raise ValueError('assertions required by native verifier')
    old=load_registry(HERE.parent/'Registry.json')
    primes=(3,61,U,A,C)
    if not all(old(p) for p in primes) or Q*Q+Q+1!=prod(primes):
        raise ValueError('incorrect complete fixed output factorization')
    base=HERE.parent/'F2H8/Satellite'
    regs=[old,*[load_registry(base/f'{n}.json') for n in ('DonorRegistry','DaughterRegistry','U10Owners','P6Registry')]]
    c6=load_registry(HERE/'C6Registry.json')
    tail=load_registry(HERE/'C6TailRegistry.json')
    sigma_c6=sum(C**i for i in range(7))
    if not c6(C6_DONOR) or sigma_c6%C6_DONOR or not sigma_c6%C6_DONOR**2:
        raise ValueError('wrong C6 donor certificate or output valuation')
    if not tail(TAIL_DONOR) or TAIL_DONOR!=sum(201923**i for i in range(5)):
        raise ValueError('wrong tail donor certificate or output')
    for filename,digest,closed,expected in STAGES:
        stage_registries=regs+[c6,tail] if filename=='C6Refined.tree.gz' else regs
        reg=lambda p:any(c(p) for c in stage_registries)
        raw=gzip.decompress((HERE/filename).read_bytes())
        if sha256(raw).hexdigest()!=digest:raise ValueError(f'wrong digest: {filename}')
        opened={}
        def observe(l,d,s):
            e=dict(s.exact)
            opened[l]=(e.get(C),e.get(A))
        res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False,open_selector=observe)
        if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,closed,len(expected),expected):
            raise ValueError(f'wrong exact partial receipt: {filename}')
    return {'status':'OPEN','kind':'EXACT_SECOND','key':[19,30],'f':2,'h':2,'closed':closed,
            'open':res.open_leaves,'residual_CA':list(opened.values()),'sha256':digest}


if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
