"""Authenticate the two open anchor-2/x12 exact seeds and their paid blocks."""
from functools import cache
from hashlib import sha256
import json
from math import gcd,isqrt,prod
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent
H=HERE.parents[1]
sys.path.insert(0,str(H/'A'))
from Scope import BASE,PAIRED,V,packet,seed
from Hybrid2x12 import REPLAY,RULES,SPLITS
local_seed,replay_bans,registries=(REPLAY[k] for k in ('local_seed','replay_bans','registries'))
from BigPrime import load_registry

D1=220565994268871118344609162830998722511425551
P1=817391352097538842842242989655056210416266242067662687
P1F=(3,13,1249,25603,261144787,347142451,526429339,P1)
CERT={
    P1:(379168129657,2265601181350331882366328889747),
    2265601181350331882366328889747:(163116484651,1373216981),
    353070780503432874417741984938824011499:(4108801,130285048927293817309),
    130285048927293817309:(52224903485999,),
    23280019128724694477380389391:(12315951853,63007768046375821),
    1314825435597615274913540679176170005577:(216833027,5697323,149162250533707,665111),
    1499871706587055654567639:(163601,75017,33277753),
    2703064314151380546266527:(752161565364059,),
    1433949655316058148843:(967,75967,23333),
    12381009896424062089536851067943:(93237920136984868731467,),
    93237920136984868731467:(308734834890678373283,),
    308734834890678373283:(48353919769,),
    3808137135953901775758446609697106549:(6314187734127058131807979018181,),
    6314187734127058131807979018181:(1299047381971,1368161),
}
D2_FACTORS=(3,19,37,12570529,10797109159,1187962900783,620028665425835620056541,RULES[2][0])
J_FACTORS=(306463,4687039969951093,1478243295823077539672966479,SPLITS['KGe2x12'])


def sigma(p,e):return (p**(e+1)-1)//(p-1)


@cache
def registry():
    old,_=registries({k:v for name in ('LateStock.json.gz','Price2x12Chains.json.gz','Hybrid22Chains.json.gz','TerminalOwnerChains.json.gz')
                      for k,v in packet(H/'A'/name)['ecpp'].items()})
    extra=load_registry(H/'D/Anchor2D2Registry.json')

    @cache
    def prove(p):
        if BASE(p) or old(p) or extra(p):return True
        if p not in CERT:return False
        div=prod(CERT[p]); assert div>isqrt(p) and (p-1)%div==0
        # Pocklington: use a separate exact modular witness for each prime
        # divisor of the known factor F > sqrt(p) of p-1.
        for q in CERT[p]:
            assert prove(q)
            assert any(pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1 for a in range(2,100))
        return True
    return prove


def terminal(e):
    assert __debug__ and e in (1,2) and replay_bans()['whole_h6_forbids']==5
    j=719850697; d=SPLITS['KGe2x12']; q=RULES[e][0]
    a=json.loads((H/'A/Terminals2x12.json').read_bytes())['branches'][e-1]
    reg=registry()
    base=local_seed(seed(2,12)); B,s=V._seed(base,reg)
    assert reg(d) and V._arithmetic(s).d%d==0
    parent=base+f'exact {d} {e}\n'; _,pstate=V._seed(parent,reg)
    assert reg(q) and V._arithmetic(pstate).d%q==0
    text=parent+f'exact {q} 2\n'; assert text==a['seed']
    b,st=V._seed(text,reg); ar=V._arithmetic(st)
    assert b==B==a['budget'] and not ar.conflict and ar.x*ar.d<=B
    cap=B//ar.x; ext=cap//ar.d
    assert (ar.x,ar.sigma,ar.d,cap,ext)==(a['X'],a['sigma'],a['D'],a['cap'],a['ext'])
    assert tuple(map(tuple,a['exact']))==st.exact and st.ban=={5} and bool(st.euler)==a['euler_fixed']==(e==1)
    assert [(p,h-V._vp(ar.sigma,p)[0]) for p,h in st.exact if h>V._vp(ar.sigma,p)[0]]==[tuple(x) for x in a['exact_gaps']]
    named={p:c for p,c in a['known_owners']}
    assert all(reg(p) and V._vp(ar.d,p)[0]==c for p,c in named.items())
    assert all(reg(p) for p in J_FACTORS) and prod(J_FACTORS)==sigma(j,12)
    if e==2:
        assert all(reg(p) for p in D2_FACTORS) and prod(D2_FACTORS)==sigma(d,2)
        assert 12570529 not in named
        for p in (12570529,15901,38167,38239):
            assert reg(p) and ar.d%p==0
            named[p]=V._vp(ar.d,p)[0]
    else:
        assert D1 in named and reg(P1) and all(reg(p) for p in P1F)
        assert prod(P1F)==sigma(D1,2)
    unpaid=ar.d//prod(p**c for p,c in named.items())
    assert unpaid*prod(p**c for p,c in named.items())==ar.d
    rows=dict(st.exact); S=next(p for p,h in st.exact if h==6)
    blocks=[]
    for source,k in ((S,7),) if e==1 else ((S,7),(q,3)):
        Z=gcd(unpaid,sigma(source,k-1)); assert Z>1 and reg(k) and Z%k
        blocks.append((k,Z))
    assert prod(Z for _,Z in blocks)==unpaid and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return text,B,st,ar,named,blocks


def split(B,st,ar,p):
    assert registry()(p) and ar.d%p==0 and p not in dict(st.exact)
    for ch in V._split(st,ar,p,B):
        a=V._arithmetic(ch)
        if not a.conflict and a.x*a.d<=B and a.sigma<=2*a.x:
            yield dict(ch.exact)[p],ch,a


def main():
    rows=[]
    for e in (1,2):
        text,B,st,ar,named,blocks=terminal(e)
        row=dict(scope=[2,6,2,719850697,12,e,2],seed_sha256=sha256(text.encode('ascii')).hexdigest(),
                 fixed_euler=bool(st.euler),known_owners=len(named),blocks=[[k,len(str(W))] for k,W in blocks],
                 original_triple_closed=False)
        if e==1:
            row['split']={'prime':D1,'live':[[h,len(str(a.x*a.d))-1] for h,_,a in split(B,st,ar,D1)]}
        rows.append(row)
    print(json.dumps(rows,sort_keys=True))

if __name__=='__main__':main()
