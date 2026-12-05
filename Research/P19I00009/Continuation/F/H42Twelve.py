"""Exact h42 L12 child partition using authenticated complete sigma."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42 import check as setup,registry,O,R,E,FACT,seed,evaluate
from Close64 import exact_split
from Roles import known

P=FACT[1]
Q=30833578467124220657898310337262581434346548221688791575258777659257457433487805448368328560933603273547258367739614045736629527278191350303965183


def exact():
    setup();r=registry((Path(__file__).with_name('H42TwelvePrimes.json'),));O.owner_registry=lambda:r
    assert r(Q) and r(10531) and Q*10531==R.C.sigma(P,12)
    base=seed(42);assert 12 in E.split(base,P);rows={**base,P:12}
    return rows,exact_split(rows,Q,E.split(rows,Q))

if __name__=='__main__':
    p,s=exact();print(json.dumps(s),flush=True)
    strict=sys.argv[1:]==['--check']
    if strict:assert s['spectrum']==[2] and s['first_unaffordable']==7
    for e in ([2] if strict else map(int,sys.argv[1:])):
        assert e in s['spectrum'];r={**p,Q:e};X,o,D=E.state(r);ns=known(r,D,(*FACT,Q,10531))
        es={q:E.split(r,q) for q in ns};no=[q for q,h in es.items() if not h];odd=[q for q,h in es.items() if h and all(a%2 for a in h)]
        if no or len(odd)+e%2>1:z=dict(closed=True,empty=no,forced_euler=odd)
        else:
            try:z=evaluate(p,e,Q,(*FACT,10531),(P,))
            except AssertionError:z=dict(closed=False,why='role_guard')
        print(json.dumps(dict(scope=[12,42,P,12,Q,e],**z)),flush=True)
        if strict:
            assert z['closed'] and z['floor']==3046 and not any((z['named'],z['interior'],z['free'],*z['env']))
            print(json.dumps(dict(scope=[12,42,P,12],split=s,covered=[2],remaining=[],closed=True)),flush=True)
