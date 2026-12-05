"""Bind the scoped, duplicate-free owner-height cuts to the cold proof."""
from R6OwnerCuts import check,json
COMMON={1597:[2,4,6,8,14,20,24],363889:[4,6,10,12,14,16,20,24],4241:[2,4,6,8,10,14,20,24]}
ROWS={6:(19531,[6,10,12,16,20]),10:(12207031,[2,8,10,14,20,22]),12:(305175781,[4,6,10,12,14,20,22,24])}
if __name__=='__main__':
    z=check();assert z['scope']==[18,1,3,18] and [t['v5'] for t in z['rows']]==list(ROWS)
    for t in z['rows']:
        e=t['v5'];p,hs=ROWS[e];expected={(q,h) for q,gg in (COMMON|{p:hs}).items() for h in gg};rs=[(q,h) for q,h,_,_ in t['cuts']];assert len(rs)==len(set(rs))==len(expected) and set(rs)==expected
    print(json.dumps(z),flush=True)
