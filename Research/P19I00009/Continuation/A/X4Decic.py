"""Exact certified compulsory-prime emptiness for primary x4 height ten."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Upper import problem,split
from X4Local import sigma
from X4GridPrice import V
from BigPrime import PrimeRegistry

OWNER=266674348702845537857181152421227919835845050198852908767755165111299891377875293881077075725501105800190751979278158636380184027287991070131278043629115804929039337345663597462530306057451655712442563067819608077550520082456151758432603570401717939219


def run():
    assert __debug__
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==10);assert not s.euler
    chain=json.loads(Path(__file__).with_name('X4DecicChainDraft.json').read_bytes())
    assert chain[0][0]==OWNER and PrimeRegistry({str(OWNER):chain})(OWNER)
    assert sigma(p,10)%OWNER==0 and c.d%OWNER==0 and OWNER not in dict(s.exact)
    live=[];detail=[]
    for ch in V._split(s,c,OWNER,B):
        v=V._arithmetic(ch);k=dict(ch.exact)[OWNER];reasons=[]
        if v.conflict:reasons.append('exact-sigma conflict')
        if v.x*v.d>B:reasons.append('size')
        if v.sigma>2*v.x:reasons.append('abundancy')
        if not reasons:live.append(k)
        detail.append(dict(height=k,reasons=reasons))
    assert live==[]
    return dict(scope=[2,6,2,719850697,4,p,10],owner=OWNER,ecpp_rows=len(chain),enumerated=detail,open=live,closed=True,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4DecicReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
