"""Exact roughness acquisition for coprime unrooted geometric blocks."""
from FrozenCore import *
from math import gcd,isqrt
from functools import cache
from StrengthCore import phi
from subprocess import run

@cache
def residue_kind(n,z,d):
    # For these roots, d is odd prime; the only possible nonprimitive factor
    # is d and the script checks whether it remains in the actual block.
    return pc.prime64(d) and d%2==1 and n%2==1 and n%d!=0 and phi(z,d)%n==0

def find_form(n,rows):
    for z,f in rows:
        d=f+1
        if residue_kind(n,z,d):return z,d
    raise ValueError(('no primitive order description',n.bit_length()))

@cache
def verify_atom(n,z,d,R,scanner=None):
    assert residue_kind(n,z,d)
    M=2*d;K=(R-1)//M
    if scanner is None:
        assert R<=200000000,'higher scan requires compiled scanner'
        assert all(n%(1+M*k) for k in range(1,K+1));return R+1
    cmd=[scanner,str(R),str(M),'10800',str(d),'1']
    cp=run(cmd,input=f'{n}\n{z}\n',text=True,capture_output=True,timeout=10800,check=True)
    assert cp.stdout.strip()==f'PASS {R} {M} 1 {K}'
    return R+1

def supplement(s,rr,ee,h,manualR,scanner=None):
    from CubeStrength import bound_present,support_context,block_groups
    ctx=support_context(s,rr);raw,even,U=bound_present(s,rr,ee,h,ctx)
    blocks=[n for n in block_groups(s,U) if isqrt(n)**2!=n]
    assert set(map(str,blocks))==set(manualR)
    fs=[];maybe=[]
    for z in blocks:
        R=manualR[str(z)];assert type(R)==int and R>=0
        if R<3:b=1
        else:
            root,d=find_form(z,list(s.rows.items()));b=verify_atom(z,root,d,R,scanner)
        fs.append(b)
        if z%4==1:maybe.append(b)
    from math import prod
    total=prod(fs);discount=max([1,*maybe]);assert total%discount==0
    best=raw*total if s.fixed_euler else min(raw*total,even*(total//discount))
    return best,raw,even
