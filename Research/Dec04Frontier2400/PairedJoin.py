"""Final coordinate union from exact completed receipts (bookkeeping only)."""
from pathlib import Path
import json
H=Path(__file__).resolve().parent/'LinearWide'
def load(n):return json.loads((H/n).read_bytes())
def expand(rs):return {(int(i),j) for i,ls in rs.items() for a,b in ls for j in range(a,b+1)}
def run():
    p=load('Paired/Post160.json');assert p['K']==160 and int(p['lower_exclusive'])==10**149
    pos=expand(p['remaining_positive']);axis=expand(p['remaining_axes']);assert len(pos)==20181 and len(axis)==230 and not pos&axis
    pk=load('PairedUpper518.json');hi={tuple(k) for k in pk['direct']};rs=pk['rows'];f={tuple(r['ij']) for r in rs};assert all(r['status']=='excluded' for r in rs) and (len(hi),len(f),sum(r['fermat_survivors'] for r in rs))==(489,280,13044) and not hi&f
    cuts=hi|f
    for n in ('Paired536.json','Paired535.json'):
        rr=load(n)['rows'];s={tuple(r['ij']) for r in rr};assert not cuts&s and len(s)==len(rr) and all(r['status']=='excluded' for r in rr);cuts|=s
    assert len(cuts)==857 and len(cuts&pos)==811 and not cuts&axis and len(pos-cuts)==19370;return dict(positive=len(pos-cuts),axes_and_origin=len(axis),internal_A=0,internal_C=0,upper_total=len(cuts),upper_previously_removed=46)
if __name__=='__main__':assert __debug__;print(json.dumps(run()))
