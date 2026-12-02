"""Cold replay of the new independent (19,30)/(19,46) proof packet, stdlib only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from FrozenCore import *
from collections import Counter
from hashlib import sha256
from math import gcd, prod
from subprocess import run
from AbundanceTwelve import check_rough, tries
from StrengthCore import branch_context, bound, parity

sys.path.insert(0,str(R/'Session20261126'))
from PivotCheck import exact_leaf


def require_cutoff():
    if not __debug__:raise RuntimeError('assertions required')


def raw46():
    cert=load(K46/'certs/cert46_q6_closed.json')
    table=load(R/'DualKeyBreakthrough2400/F/Forest238.json')
    rect={(a,b) for a in range(2,29,2) for b in range(2,35,2)}
    assert {tuple(map(int,k.split(','))) for k in table}==rect
    cnt=Counter(row[0] for row in table.values())
    assert cnt=={'closed':143,'direct':38,'open':57}
    olda={tuple(map(int,k.split(','))) for k,v in table.items() if v[0]!='open'}
    oldb={tuple(x['cell']) for x in cert['closedCells']}
    rest={tuple(ab) for ab in cert['openCellsRemaining']}
    assert len(oldb)==12 and len(rest)==45 and (olda|oldb|rest)==rect
    assert not (olda&oldb or olda&rest or oldb&rest)
    return {f'{a}_{b}' for a,b in rest}


def prior30():
    raw=L.all_cells()
    assert sorted(raw)==[1,2,12,18]
    assert [len(m) for m,t in raw.values()]==[53,11,70,80]
    assert [t for m,t in raw.values()]==[215,31,283,213]
    domain={f'{f}_{h}':s for f,(m,t) in raw.items() for h,s in m.items()}
    cov=load(K30/'Coverage.json')
    closed=set(cov['closed']);opens=set(cov['open'])
    assert len(domain)==214 and len(closed)==37 and len(opens)==177
    assert closed.isdisjoint(opens) and closed|opens==set(domain)
    book=load(R/'DualKeyBreakthrough2400/E/Domain.json')
    assert ecpp(L.T,book['pivot_ecpp']) and ecpp(L.Q2,book['fibers']['2']['second_pivot_ecpp'])
    assert C.sigma(19,30)==L.T
    for q in (L.Q1,L.Q12,L.Q18):assert pc.prime64(q)
    return {k:domain[k] for k in opens}


def base46_primes():
    p=(R/'Night2400/C11/DeepLeaves.json.gz').read_bytes()
    assert sha256(p).hexdigest()=='ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b'
    b=json.loads(gzip.decompress(p))['ecpp']
    assert ecpp(O.q,b[str(O.q)]) and ecpp(O.g0,b[str(O.g0)]) and pc.prime64(O.D)
    assert C.sigma(19,46)==O.q and C.sigma(O.q,6)%(O.D*O.g0)==0


def verify_cases(records,k,domains):
    _,_,bp=bank()
    used=set()
    for name,p in sorted(records.items(),key=lambda item:tuple(map(int,item[0].split('_')))):
        assert name in domains and name not in used
        f,g=map(int,name.split('_'));rows=[tuple(map(int,t)) for t in p['rows']]
        expected=list(domains[name].rows.items()) if k==30 else [(19,46),(O.q,6),(O.g0,f),(O.D,g)]
        assert expected==rows
        st=C.State(rows)
        assert not st.conflict and st.base<=B
        rr=p['roots'];ed=p['owners'];head=p['head'];e=p['ecpp'];vertices=set(rr)|{z for z,t in ed}
        assert {int(n) for n in e}<=vertices
        @cache
        def check(n):
            assert type(n)==int and n>2
            if str(n) in e:return ecpp(n,e[str(n)])
            if n<2**64:return pc.prime64(n)
            return bp(n)
        assert all(check(x) for x in rr)
        if p['method']=='forest':
            C.validate_forest(st,rr,ed,head,check)
            n=C.Forest(st,rr,ed,head).lower()[0]
            m=exact_leaf(rows,rr,ed,head)
            assert n==m==int(p['lower']) and n>B,(k,name)
        else:
            assert p['method']=='strength'
            # Certify soundness of present/absent roots before any pruning.
            C.validate_forest(st,rr,ed,head,check)
            ctx=branch_context(st,rr)
            assert ctx['absent']==p['absent']
            if ctx['impossible']:
                n=B+1
            else:
                s=C.State(rows,absent=ctx['absent']);C.validate_forest(s,rr,ed,head,check)
                r,z,U=bound(s,rr,ed,head,ctx)
                assert r>=C.Forest(s,rr,ed,head).lower()[0]
                n=parity(s,rr,ed,r,z,U,p['trial'])
            assert n==int(p['lower']) and n>B,(k,name)
        used.add(name)
        print(f'PASS ({19},{k}) {name}: {p["method"]}, floor {len(str(n))-1}, roots {len(rr)}, owners {len(ed)}',flush=True)
    return used


def main():
    require_cutoff()
    p=load(HERE/'Certificates.json')
    assert p['baseline']=='b432094fc9f9811f2a35c4e36bad1884f19ba519'
    d30=prior30();d46=raw46();base46_primes()
    for k,domain in [(30,d30),(46,d46)]:
        rec=p[str(k)];used=verify_cases(rec['cells'],k,domain)
        assert set(rec['remaining'])==set(domain)-used and len(rec['remaining'])==len(domain)-len(used)
        print(f'PASS ({19},{k}) exact partition: {len(domain)} = {len(used)} new + {len(rec["remaining"])} remaining',flush=True)
    q12=p['q12']
    levels={(a,j) for j in range(6,11) for a in range(7 if j==6 else 0, 41 if j==10 else 47)}
    closed=set()
    assert check_rough()==38461
    for key,opt in q12['closed'].items():
        a,j=map(int,key.split(','))
        assert (a,j) in levels and (a,j) not in closed
        got=tries(a,j,opt[0]);assert got and list(got)==opt and not got[2]
        closed.add((a,j));print(f'PASS q^12 level ({a},{j}): cap={opt[0]}, tested={opt[1]}',flush=True)
    rest={tuple(x) for x in q12['remaining']}
    assert rest==levels-closed and len(rest)==len(q12['remaining'])
    print(f'PASS q^12 exact partition: {len(levels)} = {len(closed)} new + {len(rest)} remaining',flush=True)
    if '--history' in sys.argv:
        commands=[R/'FlashOvernight2400/Keys1930/Verify1930.py',R/'FinalNight2400/TenNext/Verify46.py',
                  R/'FinalNight2400/TenNext/VerifyAlternate.py',R/'FinalNight2400/TenNext/VerifyDOne.py']
        for path in commands:
            run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path)],check=True)
    print('NO FULL KEY OR OPEN SHARD CLOSED',flush=True)

if __name__=='__main__':main()
