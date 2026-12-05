"""Independent arithmetic audit of Round 3 x2 after the checked Round 2 nine-source roster."""
import json
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = 10**2400
P, Q = 9163816273, 111753857
W = 1517447385988826624856071573502814124388188817307601190223067900871037679977
T = sum(19**i for i in range(31))
PREFIX = {19: 30, 719850697: 2, 43534329360652033: 2, T: 2, W: 6, P: 1, Q: 2}
SOURCES = [1151159, 109173377, 113111461, 133923541, 139011311, 159245201,
           169442731, 174106909, 261321733]


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def sigma(q, e):
    return (q**(e+1)-1)//(q-1)


def valuation(n, q):
    j = 0
    while n % q == 0:
        j += 1
        n //= q
    return j


def trial_prime(n):
    return n == 2 or n % 2 == 1 and n > 2 and all(n % d for d in range(3, isqrt(n)+1, 2))


def row_state(rows):
    x = prod(p**h for p, h in rows.items())
    s = prod(sigma(p, h) for p, h in rows.items())
    require(s % 4 == 2, 'Euler row premise')
    o = s//2
    d = o//gcd(x, o)
    missing = {p: h-valuation(o, p) for p, h in rows.items()}
    return x, o, d, missing


def roots(p, d):
    # A generator of the d-torsion cycles through exactly d distinct residues.
    for base in range(2, p):
        g = pow(base, (p-1)//d, p)
        seen = [1]
        x = g
        while x != 1:
            seen.append(x)
            x = x*g % p
            require(len(seen) <= d, 'subgroup order')
        if len(seen) == d:
            return [x for i, x in enumerate(seen) if gcd(i,d)==1]
    raise ArithmeticError('subgroup generator missing')


def ladder(p, d, depth):
    rr = roots(p,d)
    m = p
    for _ in range(depth):
        yield rr, m
        # Multiplicative lift, independently of the product's derivative formula.
        mm = m*p
        new = [pow(x, p, mm) for x in rr]
        require(all(z % m == x and pow(z, d, mm) == 1 for x, z in zip(rr, new)), 'bad lift')
        rr, m = new, mm


def odd_first(residues, modulus, exclude):
    def least(r):
        r += modulus if r%2 == 0 else 0
        while r in exclude:
            r += 2*modulus
        return r
    return min(map(least, residues))


def output_cut(rows, q, paired=None):
    x,o,d,need=row_state(rows)
    if x*d>B or o%5==0 or o%7==0 or any(k<0 for k in need.values()):
        return True
    c=B//x
    e=need[q]
    require(e>0 and q>5031 and (paired is None or paired>5031), 'bad return target')
    ex=set(rows)|{1,5,7}
    all_orders = [a for a in range(3,5032,2) if (q-1)%a==0]
    # Pay an independent, conservative strip on any possibly affected fixed column.
    strip=prod(p**v for p,v in need.items() if p not in (q,paired) and
               any(a%p==0 or gcd(a,p-1)>1 for a in all_orders))
    require(x%strip==0, 'strip must divide fixed input')
    budget=B*strip//(x*d)
    best={}
    for a in all_orders:
        for k,(r,rm) in enumerate(ladder(q,a,e),1):
            rr=odd_first(r,rm,ex)
            if rr**(a-1)>c:
                break
            options=[((rr-1)**len(r)+rm-1)//rm]
            if paired is not None and (paired-1)%a==0:
                for t, tm in ladder(paired,a,need[paired]):
                    # Solve from the paired-side residue with the opposite CRT inverse.
                    inv=pow(tm,-1,rm)
                    v=odd_first((b+tm*((z-b)*inv%rm) for b in t for z in r),tm*rm,ex)
                    if v**(a-1)>c:
                        break
                    den=tm*rm
                    options.append(((v-1)**len(r)+den-1)//den)
            best[k]=min(min(options),best.get(k,budget+1))
    # Enumerate unordered partitions, pruning only strict excess of effective budget.
    def affordable(left, minimum, cost):
        if left==0:
            return True
        return any(affordable(left-j,j,cost*price) for j,price in best.items()
                   if minimum<=j<=left and cost*price<=budget)
    return not affordable(e,1,1)


def verify():
    old=json.loads((HERE.parent/'Round2/X2NestedReceipt.json').read_bytes())
    require(old['scope']==[2,6,2,719850697,2,P,1,Q,2] and old['bans']==[5,7] and
            old['remaining']==[[r,66] for r in SOURCES], 'incorrect predecessor roster')
    owner=36079829281
    require(all(map(trial_prime,(*SOURCES,owner,P,Q,67,83,157))), 'prime fixture')
    require(Q-1==128*67*83*157 and 67*83>5031 and 3**5031>B, 'size and Q orders')
    require(P%4==1 and P+1==2*41*Q and row_state(PREFIX)[3][Q]==1, 'Euler and return premise')
    split_rows={}
    for r in SOURCES:
        rows={**PREFIX,r:66}
        if r in SOURCES[:2]:
            require(output_cut(rows,r),'unclosed self return')
        elif not output_cut(rows,W,r):
            x,_,d,_=row_state(rows)
            paid=valuation(d,owner)
            require(paid>0 and owner not in rows, 'owner not forced')
            h=paid+(paid&1)
            visited=[]
            while x*(d//owner**paid)*owner**h<=B:
                require(output_cut({**rows,owner:h},W,r),'unclosed owner-height return')
                visited.append(h)
                h+=2
            split_rows[r]=[visited,h]
    require(split_rows=={r:[list(range(2,21,2)),22] for r in SOURCES[2:4]},'owner cover differs')

    minima={}
    triples=[]
    for a in (67,83,157):
        rr=0
        require(all(p==Q or (p!=a and (p-1)%a) for p in PREFIX),'Q=4 layer contamination')
        for k,(rs,m) in enumerate(ladder(Q,a,12),1):
            r=odd_first(rs,m,{1})
            price=r**(a-1)
            minima[a,k]=price
            if k==1:
                triples += [(z+(1-z%2)*m)**(a-1) for z in rs]
            if price>B:
                rr=k
                break
            require(price>=2**(1328*k),'per-unit input lower bound')
        require(rr=={67:5,83:4,157:3}[a],'wrong monotone Q lift tail')
    x,o,d,_=row_state({**PREFIX,Q:4})
    cheapest=sorted(triples)[:3]
    # Each missed translate delays an odd base by at least 2Q; even for the
    # smallest order it is already above the 3rd cheapest exhibited price.
    require((2*Q)**66>cheapest[-1],'overlooked translate')
    prices=[prod(cheapest),min(minima[a,2] for a in (67,83,157))*cheapest[0],
            min(minima[a,3] for a in (67,83,157))]
    require(valuation(o,Q)==1 and all(x*d*n>B*Q**3 for n in prices),'Q=4 strict price')
    x6,o6,_,_=row_state({**PREFIX,Q:6})
    require(valuation(o6,Q)==1 and x6*2**(1328*5)>B,'monotone Q>=6 price')
    return dict(source_count=len(SOURCES), owner_splits=split_rows, Q4_bits=[(x*d*n//Q**3).bit_length() for n in prices],
                Q6_input_bits=(x6*2**(1328*5)).bit_length(), exact_P1_branch=True,
                whole_key=False, whole_shard=False)


if __name__=='__main__':
    print(json.dumps(verify(), indent=2))
