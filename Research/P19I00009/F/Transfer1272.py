"""Exact conditional linear-Euler projection for canonical (19,30), f12/h72."""
from fractions import Fraction
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Check import BASE, R19, T, sig, state, vp

S = 130027
ROWS = {19: 30, T: 12, S: 72}
HINTS = (854308671269, 17970716453)


def strip(n, ps):
    return n // prod(p**vp(n, p) for p in ps)


def floor10(n):
    return len(str(int(n))) - 1


def ceildiv(a, b):
    return (a+b-1)//b


def parity(Z, idx, stop=10**6):
    if isqrt(Z)**2 == Z:
        return 1
    assert Z % idx
    # Testing composite candidates too cannot push the lower bound too high.
    return next((d for d in range(2*idx+1, stop, 2*idx) if vp(Z, d) % 2), stop)


def crt(a, m, b, n):
    assert gcd(m, n) == 1
    return (a + m*((b-a)*pow(m, -1, n) % n)) % (m*n)


def internal(Z, idx, M, low, high, limit=2500):
    if high < low:
        return False, 0
    assert Z % idx and gcd(4*idx, M) == 1
    # Every prime factor of this peeled Phi_idx block is 1 mod 2*idx.
    qr, qm = crt(-1, M, 1, 4*idx), 4*idx*M
    cm = 2*idx*M
    cr = crt((-Z) % M, M, 1, 2*idx)
    q0 = low+(qr-low)%qm
    clo, chi = ceildiv(Z, high), Z//low
    c0 = clo+(cr-clo)%cm
    nq, nc = max(0, (high-q0)//qm+1), max(0, (chi-c0)//cm+1)
    if min(nq, nc) == 0:
        return False, 0
    if min(nq, nc) > limit:
        return True, 0
    Q = range(q0, high+1, qm) if nq <= nc else (Z//c for c in range(c0, chi+1, cm) if Z%c == 0)
    return any(low <= q <= high and q % qm == qr and Z % q == 0 and pow(2,q-1,q)==1 for q in Q), min(nq,nc)


def derive():
    assert __debug__
    sys.path.insert(0, str(R19 / 'LeadCells'))
    import ManyTargets as M
    from OwnerReserve import owner_registry
    assert all(owner_registry()(p) for p in (*ROWS, *HINTS, 13, 73))
    X, out, D = state(ROWS)
    assert all(D%p==0 for p in HINTS)
    ext = BASE//(X*D)
    Y = prod(p**(ROWS[p]-vp(out,p)) for p in (T,S))
    raw, nonlinear_or_named, costs, _, gaps = M.cost(ROWS, (T,S), hints=HINTS, details=True)
    assert gaps == [11,71] and all(p in costs for p in HINTS)
    cutoff = raw/BASE
    assert raw/nonlinear_or_named > BASE and cutoff > 1
    blocks = {13:strip(sig(T,12), ROWS.keys()|costs.keys()),
              73:strip(sig(S,72), ROWS.keys()|costs.keys())}
    D0 = prod(blocks.values())
    assert D0 == strip(D,costs) and gcd(*blocks.values()) == 1
    assert all(z % idx for idx, z in blocks.items())
    cols = {}
    for p in costs:
        c=vp(D,p)
        col=[]
        e=c+c%2
        while (extra:=p**(e-c))<=ext:
            cost=M.ratio(p,e,(T,S),gaps,ROWS,out)
            if cost is not None:
                z=sig(p,e)
                visits=tuple(vp(z,t) for t in (T,S))
                col.append((extra,cost,visits,strip(z,ROWS.keys()|costs.keys())))
            e+=2
        assert min(a[1] for a in col)==costs[p]
        cols[p]=col
    payment={p:min(x[0] for x in r) for p,r in cols.items()}
    E=prod(payment.values())
    par={i:parity(z,i) for i,z in blocks.items()}
    # For exterior q, all other bases are ordinary. If the emitter divides a
    # block, reserve the other block and its parity; otherwise reserve both.
    reserves={i:(D0//z)*prod(par[j] for j in par if j!=i) for i,z in blocks.items()}
    reserves[0]=D0*prod(par.values())
    budgets={i:BASE//(X*(D//D0)*E*pay) for i,pay in reserves.items()}
    internal_left={}; named_left={}; anonymous_left={}; direct_tests=0
    powers=[[p**e for e in range(g+1)] for p,g in zip((T,S),gaps)]
    for j,k in product(range(gaps[0]+1),range(gaps[1]+1)):
        R=powers[0][j]*powers[1][k]; q0=max(3,2*R-1); solo=int(R*R/cutoff)
        if solo<q0:continue
        for idx,Z in blocks.items():
            yes,n=internal(Z,idx,R,q0,min(solo,Z));direct_tests+=n
            if yes:internal_left.setdefault((j,k),[]).append(idx)
        # There is no anonymous interior emitter here: q itself is exterior.
        for p,cs in cols.items():
            for x,cost,(u,v),C in cs:
                if u+j>gaps[0] or v+k>gaps[1]:continue
                hi=min(solo,ext//((E//payment[p])*x),int(R*R*costs[p]/(cutoff*cost)),C//((-C)%R or R))
                if hi>=q0:named_left[(j,k)]=max(named_left.get((j,k),0),(hi+1)//(2*R))
        limits={}
        for idx,budget in budgets.items():
            if ext//E<q0:continue
            entry=[]
            low=Fraction(2*q0*q0)*cutoff/(3*R*R)
            top=(3*budget-1)//(2*q0*q0)
            if low>min(top,Y//R):continue
            for i,v in product(range(gaps[0]-j+1),range(gaps[1]-k+1)):
                H0=powers[0][i]*powers[1][v]
                if not low<=H0<=top:continue
                qhi=min(solo,ext//E,isqrt(min((3*budget-1)//(2*H0),int(3*R*R*H0/(2*cutoff)))))
                kmax=(qhi+1)//(2*R); kmax-=(kmax+1)%2
                if kmax>=1:entry.append((i,v,kmax))
            if entry:limits[idx]=entry
        if limits:anonymous_left[j,k]=limits
    return locals()


def finite(z, width=4095):
    """Closed integer scan only where every possible emitter role fits the bound."""
    al = z['anonymous_left']
    records = {}
    for (j,k), roles in al.items():
        if (j,k) in z['named_left']:
            continue
        top = max(b for rows in roles.values() for _,_,b in rows)
        if top > width:
            continue
        R = T**j*S**k
        tests = 0
        passed = []
        blocked_order = []
        for u in range(1, top+1, 2):
            if u%T==0 or u%S==0:
                # Exact positive/zero depths all require nonzero residue after division.
                # At the upper debt, divisibility would violate fixed capacity, too.
                continue
            q = 2*R*u-1
            tests += 1
            if any(q!=p and (q%p==0 or pow(p,q-1,q)!=1) for p in (2,3,5,7,11,13,17,19,23,29,31,37,41)):
                continue
            # A genuinely exterior Euler q needs an ordinary emitter r^a.
            # Using the disjoint reserve q*r^a<=budget for each remaining
            # role, relax r>=3 and exhaust all affordable nontrivial odd orders.
            caps = [z['budgets'][idx]//q for idx, rr in roles.items() if any(u<=b for _,_,b in rr)]
            assert caps
            cap = max(caps)
            d = 3
            while 3**(d-1)<=cap:
                d+=2
            if q>d and all((q-1)%ell for ell in range(3,d,2)):
                blocked_order.append([u,d])
                continue
            passed.append([u,str(q)])
        records[(j,k)] = {'odd_endpoint':top,'tested':tests,'order_excluded':blocked_order,'passed':passed}
    return records


def report():
    z=derive(); al=z['anonymous_left']; q=z['budgets']
    short=finite(z)
    widths=sorted((max(b for rows in roles.values() for _,_,b in rows),(j,k)) for (j,k),roles in al.items())
    trapped = {idx:0 for idx in z['blocks']}
    for (j,k),roles in al.items():
        q0=2*T**j*S**k-1
        for idx,Z in z['blocks'].items():
            for i,v,_ in roles.get(idx,[]):
                H0=T**i*S**v
                if 2*q0*H0 > 3*Z and 0 < z['budgets'][idx]//(q0*Z) < H0:
                    trapped[idx]+=1
    shape_counts={i:sum(len(g.get(i,[])) for g in al.values()) for i in q}
    widest={i:max((k for g in al.values() for _,_,k in g.get(i,[])),default=0) for i in q}
    return {'scope':[12,72], 'raw_floor10':floor10(z['raw']),
            'named_or_nonlinear_floor10':floor10(z['raw']/z['nonlinear_or_named']),
            'owners':list(z['costs']),'block_floor10':{i:floor10(n) for i,n in z['blocks'].items()},
            'parity':z['par'],'budgets_floor10':{i:floor10(n) for i,n in q.items()},
            'internal_coordinates':len(z['internal_left']),'internal_tests_upper':z['direct_tests'],
            'named_exterior_coordinates':len(z['named_left']),'anonymous_exterior_coordinates':len(al),
            'anonymous_shape_counts':shape_counts,'largest_odd_multiplier':{i:str(w) for i,w in widest.items()},
            'trapped_by_prepaid_block_and_r_below_H':trapped,
            'narrowest_global_windows':[[j,k,str(n)] for n,(j,k) in widths[:8]],
            'short_exterior_tested':sum(row['tested'] for row in short.values()),
            'short_order_excluded':[[j,k,*x] for (j,k),row in short.items() for x in row['order_excluded']],
            'short_exterior_excluded':[list(ij) for ij,row in short.items() if not row['passed']],
            'short_exterior_still_open':[{"coord":ij, **row} for ij,row in short.items() if row['passed']]}


if __name__ == '__main__':
    print(json.dumps(report(),indent=2))
