"""Strict offline x2 forest proofs, verified by two integer recurrences."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

H = Path(__file__).resolve().parents[1]
HERE = H/'Dec06'
R = H.parent
A = H/'Continuation/A'
sys.path[:0] = [str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from Recheck import C, exact_absence_bound
from BigPrime import PrimeRegistry

B = 10**2400
SCOPE = [2,6,2,719850697,2]
P = 9163816273


def verify(packet):
    assert __debug__
    parent = json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(A/'H6Parent.py'),'2','2']))
    rows0 = dict(parent['rows'])
    assert parent['scope']==SCOPE and parent['bans']==[5,7] and P not in rows0
    doc = json.loads((H/'LocalFrontier.json').read_bytes())
    ax, = doc['refined_cells']['2,6']['nested']['scopes']['2,719850697,2']['partitions']
    assert ax['scope']==SCOPE and ax['owner']==P
    assert packet['key']==[19,30] and packet['parent']==SCOPE and packet['bans']==parent['bans']
    reg = PrimeRegistry(packet['ecpp'])
    assert C.pc.prime64(P)
    assert C.sigma(719850697,2)%P==0
    out = []
    subjects = set()
    for row in packet['proofs']:
        e=row['height']
        assert e in ax['open'] and e%2 == 0
        pairs=row.get('descendants', [])
        rows=list(rows0.items())+[(P,e)]
        for q,h in pairs:
            st=C.State(rows, absent=tuple(parent['bans']))
            assert q not in st.rows and st.D%q==0 and reg(q)
            if q>=2**64:
                subjects.add(q)
            assert h>0 and (h%2==0 or (h%4==q%4==1 and all(j%2==0 for _,j in rows)))
            rows.append((q,h))
        st=C.State(rows,absent=tuple(parent['bans']))
        assert set(st.bad)=={5,7}
        f=row['forest']; rs, os, hd=(f[k] for k in ('roots','owners','head'))
        assert 1<=hd<=1024
        subjects.update(q for q in rs+[q for q,_ in os] if q>=2**64)
        if st.conflict:
            out.append(dict(scope=SCOPE+[P,e]+[v for pair in pairs for v in pair],closed=True,
                            reason='fixed_state_conflict'))
            continue
        C.validate_forest(st,rs,os,hd,reg)
        a=C.Forest(st,rs,os,hd).lower()[0]
        b=exact_absence_bound(rows,rs,os,hd,st.bad,B)
        assert a==b and a>B and len(str(a))-1==row['floor']
        out.append(dict(scope=SCOPE+[P,e]+[v for pair in pairs for v in pair],closed=True,
                        floor=row['floor'],roots=len(rs),owners=len(os)))
    assert subjects==set(map(int,packet['ecpp'])) and out
    assert len({tuple(z['scope']) for z in out})==len(out)
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packet',type=Path,default=HERE/'X2Forest.json')
    a=p.parse_args()
    print(json.dumps(verify(json.loads(a.packet.read_bytes())),sort_keys=True),flush=True)
