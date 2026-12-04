"""Cold reconstruction of every exhaustive adaptive split; no discovery data used."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Verify as V, CheckSplit as S

def main():
    V.main();V.L.ec.update(V.J('DeepExtra.json')); c=V.J('Deep.json');h=V.J('Certificate.json')['head']; base=V.J('Live.json');out=[];assert set(base)==set(c['rows']);
    def verify(b,ax,ex,x):
        K,ids,bits,z,kids=x; assert len(set(K))==len(K) and all(0<=u<len(c['edges']) for u in ids);ed=[c['edges'][t] for t in ids];alive=V.checkrow(b,ax,ex,K,ed,h,bits)
        if not alive:assert z==None and not kids;return
        if z is None:assert not kids;out.append([b,ax,ex,bits]);return
        assert z in K and z not in ax;js=S.candidates(b,ex[0],ex[1],K,ed,z,h,zip(ax[2:],ex[2:]));assert js==[e for e,s in kids]
        for e,s in kids:verify(b,ax+[z],ex+[e],s)
    for b,rr in c['rows'].items():
        # Extra rows for a subsequently excluded parent still constitute valid local proofs.
        known={(i,j) for i,j,bits in base[b]}; got={(i,j) for i,j,_ in rr};assert known<=got and len(got)==len(rr); before=len(out)
        for i,j,row in rr:verify(b,[V.A,V.Y],[i,j],row)
        print('PASS adaptive',b,'roots',len(rr),'open leaves',len(out)-before,flush=True)
    assert out==c['live']==[], 'full h4 closure requires zero open leaves'
if __name__=='__main__':main()
