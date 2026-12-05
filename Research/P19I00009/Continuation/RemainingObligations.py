"""Expand the current typed complement into necessary supplier inequalities.

This is a work list, NOT an exclusion checker. No inequality below is assumed.
Each row states the positive return still required from primes outside its
exact rows, and the residual multiplier budget after prepaid output is held.
"""
from math import gcd,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent.parent
T=(19**31-1)//18
S={2:1517447385988826624856071573502814124388188817307601190223067900871037679977,12:130027,18:42409}
ANCHOR=43534329360652033


def axis(d):
    p=int(d['owner'])
    for e in d['open']:
        sub=d.get(f'owner={e}')
        if sub:
            for suffix in axis(sub):yield [p,e,*suffix]
        else:yield [p,e]


def paths(f):
    for first,hs in sorted(f['seconds_remaining'].items(),key=lambda z:int(z[0])):
        for h in hs:
            k=int(first);d=f['refined_cells'][f'{k},{h}'];root=[k,h]
            if k==2:
                scopes=d['nested']['scopes']
                for a,p,x in f['h6_triples_remaining']:
                    tr=[a,p,x];key=','.join(map(str,tr));v=scopes[key];base=root+tr
                    if x==4 and a==2:
                        u=v['sextic_owner']['owner=2'];j=u['joint'];p1,p2=map(int,j['owners'])
                        for g,t in j['remaining']:
                            row=base+[v['partitions'][0]['owner'],6,int(v['sextic_owner']['owner']),2,p1,g,p2,t]
                            if g==10:
                                extra=u['axes'][str(p1)]['owner=10']
                                for e in extra['open']:yield row+[int(extra['owner']),e]
                            elif g==12 and str(t) in j.get('twelve_subaxes',{}):
                                extra=j['twelve_subaxes'][str(t)]
                                for e in extra['spectrum']:yield row+[int(extra['owner']),e]
                            else:yield row
                    elif 'live_scopes' in v:yield from v['live_scopes']
                    else:
                        ax,=v['partitions'];assert ax['scope']==base and ax['open']==v['remaining']
                        for e in v['remaining']:yield base+[int(ax['owner']),e]
            elif (k,h)==(18,1):
                for a in d['open']:
                    child=d.get(f'v3={a}')
                    if child:
                        for b in child['open']:yield root+[3,a,5,b]
                    else:yield root+[3,a]
            elif 'live_scopes' in d:yield from d['live_scopes']
            elif 'open_paths' in d:
                for es in d['open_paths']:yield root+[v for p,e in zip(d['owners'],es) for v in (int(p),e)]
            elif 'axes' in d:
                axes=d['axes'];children={tuple(v['scope']):v for n,v in axes.items() if n!='primary'}
                for pair in axis(axes['primary']):
                    path=root+pair
                    if tuple(path) in children:
                        for sub in axis(children[tuple(path)]):yield path+sub
                    else:yield path
            else:
                for sub in axis(d):yield root+sub


def price_task(s):
    f,h=s[:2];r={19:30,T:f,S[f]:h};vs=s[2:]
    if f==2:r[ANCHOR]=vs[0];vs=vs[1:]
    assert len(vs)%2==0
    for p,e in zip(vs[::2],vs[1::2]):assert p not in r;r[p]=e
    x=prod(p**e for p,e in r.items());out=prod((p**(e+1)-1)//(p-1) for p,e in r.items());odd=out//(out&-out);d=odd//gcd(odd,x)
    def gap(p,e):
        n=out;v=0
        while n%p==0:n//=p;v+=1
        assert v<=e
        return e-v
    gaps=[[str(p),j] for p,e in r.items() if (j:=gap(p,e))];assert gaps
    # The price problem is over *all* not-yet-fixed prime powers, not just
    # named owners. Write residual size as product(q^(k-v_q(D))).
    return dict(scope=s,euler_fixed=next((str(p) for p,e in r.items() if e%2),None),
                required_returns=gaps,unpaid_multiplier_cap=str(10**2400//(x*d)))


def build():
    f=json.loads((H/'LocalFrontier.json').read_bytes());s=list(paths(f));assert len(s)==len(set(map(tuple,s)))
    cells=sorted({tuple(v[:2]) for v in s});assert cells==sorted((int(k),h) for k,hs in f['seconds_remaining'].items() for h in hs)
    return dict(key=f['key'],status='OPEN',source='LocalFrontier.json',scope_encoding='[f,h,(anchor only for f=2),prime,exact exponent,...]; exponent zero means absent',
                missing_lemma='For each scope, show that no set of distinct unfixed odd prime powers can supply the listed valuations of their sigma outputs within the stated unpaid multiplier cap. Equivalently prove that the least product of q^(k-v_q(D)) over compatible suppliers and all compulsory owners exceeds the cap, or give an exact abundance/oversupply contradiction. Include both anonymous prepaid and free suppliers. D=odd(fixed sigma product)/gcd(odd(fixed sigma product),fixed mass).',
                independent_anchor22_interior=f['refined_cells']['2,6']['anchor22_interior'],
                rows=[price_task(v) for v in s])


if __name__=='__main__':
    d=build();p=H/'RemainingObligations.json'
    if sys.argv[1:]==['--write']:p.write_text(json.dumps(d,indent=2)+'\n',encoding='ascii')
    else:assert sys.argv[1:]==['--check'] and d==json.loads(p.read_bytes())
    print(json.dumps(dict(rows=len(d['rows']),cells=len({tuple(v['scope'][:2]) for v in d['rows']}),status='OPEN')))
