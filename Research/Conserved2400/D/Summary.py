"""Recompute the exact old set, then union prices, rather than subtracting incomparable counts."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Priced import *
import Transfer

def old():
    extra=0;out=set()
    for i in range(1,269):
        for j in range(1,102):
            m=p**i*s**j;q=2*m-1
            if L*q**10>2*B*m:out.add((i,j));continue
            if L*(402*m)**10<=2*B*m:continue
            for u in range(2,403,4):
                q=u*m-1
                if L*q**10>2*B*m or pow(2,q-1,q)==1:break
            if L*q**10>2*B*m:out.add((i,j));extra+=1
    assert len(out)==26228 and extra==38;return out

def banks(a,b):
    bs=[]
    for g in pricebank(a,b):
        bank=defaultdict(dict)
        for (y,u,v),fr in g.items():
            f=fr**16;k=f.numerator.bit_length()-f.denominator.bit_length();k+=int(f.numerator>f.denominator<<k);bank[y][u,v]=k
        bs.append(bank)
    return bs

def getk(bs,u,v):return sum(max((k for (i,j),k in pos.items() if i<=u and j<=v),default=0) for bank in bs for pos in bank.values())

def checked(a,b,K,need):
    # price for 31 and 3229 supplies from all ordinary nonfixed rows.
    # alpha>=9: q^{b(alpha-5)} >= (alpha+1)^a on q>=5. See proof for cell restriction.
    bs=banks(a,b);Y=p**268*s**101;closed=set();w=0
    for i,j in need:
        m=p**i*s**j;q=2*m-1;u,v=268-i,101-j;k=getk(bs,u,v)
        # 2^(k/16) exact upper rational-power loss; take the NEXT integer binary power
        # to compare q only against a one-time integer fifth root. This avoids exponentiating each trial.
        U=1<<((k+15)//16)
        z=(X*(10**K if q>=10**8 else 1))**b*(Y//m)**a
        limit=root(B**b*U//z,5*b)
        # Do not miss low q where premium only starts past T. Reserve direct comparison without premium there.
        for b0 in range(2,403,4):
            q=b0*m-1
            if q>limit:closed.add((i,j));w+=int(b0!=2);break
            if q in (7,11,19) or gcd(b0//2,7*11*19*p*s)>1:continue
            if any(q!=d and q%d==0 for d in Transfer.SMALL):continue
            if pow(2,q-1,q)==1:break
    return closed,w

def run(weights,K=35):
    base=old();dom={(i,j) for i in range(1,269) for j in range(1,102)};c=set(base)
    print('explicit history',len(c),flush=True)
    for a,b in weights:
        v,w=checked(a,b,K,dom-c);c|=v;print('weight',a,b,'premium',K,'new',len(v),'of which crt',w,'total',len(c),flush=True)
    remain=sorted(dom-c);obj={'weights':weights,'small_premium_log10':K,'baseline':len(base),'closed':len(c),'remain':remain}
    output=Path(__file__).resolve().parent/'High.json';data=json.dumps(obj,separators=(',',':'))+'\n'
    if '--record' in sys.argv:output.write_text(data,encoding='utf8')
    elif '--verify' in sys.argv:assert json.loads(output.read_bytes())==json.loads(data)
    print('remaining',len(remain),'sha256',hashlib.sha256(data.encode()).hexdigest(),flush=True)
if __name__=='__main__':
    assert __debug__;run([tuple(map(int,v.split('/'))) for v in sys.argv[2:] if not v.startswith('--')],int(sys.argv[1]))
