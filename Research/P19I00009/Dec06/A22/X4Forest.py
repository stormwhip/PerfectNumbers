"""Offline independent dual-recurrence verification of the remaining x4 forest."""
import argparse,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; P=HERE.parents[1];R=P.parent;A=P/'Continuation/A'
sys.path[:0]=[str(HERE),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from Recheck import C,exact_absence_bound
from BigPrime import PrimeRegistry
B=10**2400
S=[2,6,2,719850697,4];Q=23280019128724694477380389391; W=7754816752911998633338041523633
ANCHOR=[Q,6,25439,2]; BANS=(5,7)

def verify(packet):
    assert __debug__
    z=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(A/'H6Parent.py'),'2','4']))
    assert z['scope']==S and z['bans']==[5]
    local=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'X4BanSeven.py')]))
    assert local==dict(scope=S+[Q,6],bans=list(BANS))
    reg=PrimeRegistry(packet['ecpp']); rows0=dict(z['rows']);out=[];subjects=set()
    # The four historical exact partitions bind these scopes in VerifyDelta.
    # Independently check compulsory output factors before appending each row.
    assert C.sigma(719850697,4)%Q==0 and C.sigma(Q,6)%25439==0
    base_debt=C.State(list(rows0.items())+[(Q,6),(25439,2)],absent=BANS).D
    assert base_debt%331711==base_debt%418699==0
    for z in packet['proofs']:
        s=z['scope'];assert s[:9]==S+ANCHOR and len(s) in (13,15) and s[9]==331711 and s[11]==418699
        assert (s[10]==6 and len(s)==13) or (s[10] in (10,12) and len(s)==15)
        if s[10]==10:assert s[13:]==[554565081382566277,6]
        if s[10]==12:assert s[13]==W
        rows=list(rows0.items());
        for q,h in zip(s[5::2],s[6::2]):
            st0=C.State(rows,absent=BANS)
            assert q not in st0.rows and st0.D%q==0 and h>0 and (h%2==0 or (q%4==h%4==1 and all(j%2==0 for _,j in rows)))
            rows.append((q,h))
        st=C.State(rows,absent=BANS);assert set(st.bad)==set(BANS)
        f=z['forest']; rs,os,head=(f[k] for k in ('roots','owners','head'));assert 1<=head<=1024
        subjects.update(q for q in rs+[q for q,_ in os] if q>=2**64)
        C.validate_forest(st,rs,os,head,reg)
        a=C.Forest(st,rs,os,head).lower()[0];b=exact_absence_bound(rows,rs,os,head,BANS,B)
        assert a==b and a>B and len(str(a))-1==z['floor']
        out.append(dict(scope=s,closed=True,floor=z['floor'],roots=len(rs),owners=len(os)))
    assert out and subjects==set(map(int,packet['ecpp'])) and len({tuple(z['scope']) for z in out})==len(out)
    return dict(scope=S,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--packet',default='X4Forest.json');a=p.parse_args()
    print(json.dumps(verify(json.loads((HERE/a.packet).read_bytes())),sort_keys=True))
