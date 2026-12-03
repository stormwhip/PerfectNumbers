"""Emit genuine outstanding cyclotomic owner blocks for exploratory ECM."""
from math import gcd
from sympy import cyclotomic_poly, divisors
from Scope import HERE, BASE, V, cases
import json
from functools import cache
W=HERE/'Work'
@cache
def found(base,h,n):
    evidence={43,507937,13,17,19,3}
    for path in (W/'HistoricalRegistry.json',):evidence.update(map(int,json.loads(path.read_bytes())))
    for f in W.glob('*.hints'):evidence.update(map(int,f.read_text().split()))
    for p in evidence:
        while n%p==0:n//=p
    return n
owners={'H18':(187304926621,18),'A16':(43534329360652033,16),
        'A22':(43534329360652033,22),'S6':(1517447385988826624856071573502814124388188817307601190223067900871037679977,6),
        'I10D4':(2346320474383711003267,4),'I10D6':(2346320474383711003267,6),
        'Anchor2x10D4':(182112525667939520774413563504779018430819742067,4),
        'Anchor2x12D1':(9117725871317006017050219141153446886792265763004580898521,1),
        'Anchor2x12D2':(9117725871317006017050219141153446886792265763004580898521,2),
        'Anchor22x16D4':(7550870927,4), 'Anchor22x16D6':(7550870927,6),
        'Anchor22x16D10':(7550870927,10),
        'H16':(187304926621,16),
        'Anchor22D6Z2':(118486867889627969568677,2),
        'Anchor22D4Z2':(104864017600528002846806915272735069951,2),
        'Anchor22D4Z4':(104864017600528002846806915272735069951,4),
        'A2x12D1Z2':(126890967297233539684541,2),
        'A2x12D1Z6':(126890967297233539684541,6),
        'A2x12D2Z2':(394294563260266765340774290421166497466281856973609780814779,2),
        'A2x40':(719850697,40), 'A2x42':(719850697,42)}
for key,(p,h) in owners.items():
    for d in divisors(h+1):
        if d<2:continue
        n=found(p,h,int(cyclotomic_poly(d,p)))
        if n>1:
            q=f'{key}-{d}'
            (W/f'{q}.input').write_text(f'{n}\n',encoding='ascii',newline='\n')
            print(q,len(str(n)),flush=True)
