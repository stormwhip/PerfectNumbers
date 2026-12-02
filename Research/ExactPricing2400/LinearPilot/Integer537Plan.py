"""Conditional inventory only: no mass replay or nonempty CRT join."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Delta538 import F,R,Q as FRAC,K,BOTH_R,REF538,MASS_PIN,CAP,LIST_CAP,inventory,census,partition,jsonable,pinned_json,need,C7,GROUPS,SIZES
from Delta540 import choose
from Delta539 import prepare,previous,checked_previous
from PowerResidueJoin import join_power

Q=10**537
FRAC_PIN='ad64276810b78c1f04b4859389cbc37e1dfacec4c57470c7fc2075a09448c518'


def covered(d,parts,tasks):
    need((d['Q'],d['K'],d['K_A'],d['base538'],d['mass_pin'],d['cap'],d['list_cap'])==
         (str(FRAC),str(K),str(K*BOTH_R//R),REF538,MASS_PIN,CAP,LIST_CAP),'prior fractional scope')
    need(d['partition']==jsonable(parts),'prior fractional partition')
    got=[]
    for row in d['tests']:
        key=tuple(row['key']);lo,hi=row['interval'];rs=row['result']
        need(row['power']==key[2] and rs['excluded'] is True and 0<=rs['tested']<=rs['candidates']<=CAP,
             'unresolved or wrong orientation in prior fractional gap')
        if key==C7:need(rs['groups']==GROUPS and rs['sizes']==SIZES and rs['power_modulus']==49,'prior c7 allocation')
        got.append((key,lo,hi))
    need(got==tasks,'prior fractional gap inventory')
    return {p['key']:tuple(p['interval']) for p in parts}


def partitions():
    _,parts,tasks=inventory()
    d=pinned_json('Budget147Q12e536Delta.json',FRAC_PIN)
    old=covered(d,parts,tasks)
    # A later census can tighten a key; previously proved larger intervals
    # still hold, so carry the contiguous union of every audited scope.
    _,base540=previous()
    from Delta539 import REF539,REF
    base539=checked_previous(pinned_json('Budget145Q539Delta.json',REF539),base540)
    _,parts538,j,rest=prepare()
    from Delta538 import check_prior
    base538=pinned_json('Budget146Q538Delta.json',REF538)
    check_prior(base538,parts538,[j,*rest])
    for key,lohi in [*base539.items(),*((p['key'],p['interval']) for p in parts538)]:
        lo,hi=lohi
        need(lo==R,'cannot merge nonaligned inherited prefix')
        old[key]=(R,max(hi,old.get(key,(R,R-1))[1]))
    return partition(old,census(Q,K))


def plan():
    current=partitions()
    rows=[]
    for p in current:
        key=p['key']
        for lo,hi in p['gaps']:
            z=(join_power(F.A,269,1,7,lo,hi,7,cap=-1,list_cap=LIST_CAP) if key==C7 else choose((key,lo,hi),-1))
            est=z.get('projected_pairs',0);sizes=z.get('sizes',[])
            need(est<=CAP and sum(sizes)<=LIST_CAP,'integer projection exceeds cap')
            rows.append(dict(key=key,power=key[2],lo=lo,hi=hi,projected=est,sizes=sizes))
    return dict(Q=str(Q),K=str(K),fractional=FRAC_PIN,rows=rows,total_projected=sum(x['projected'] for x in rows))


if __name__=='__main__':
    z=plan();need(len(z['rows'])==8 and z['total_projected']==17_300_689,'integer planning inventory changed')
    print(json.dumps(z,indent=1))
