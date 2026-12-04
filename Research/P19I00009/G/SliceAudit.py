"""Independent review of F's analytic J^6 branch in each anchor-16 i10 slice."""
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Rebuild import A,B,N,Q,T,add,arithmetic,registry,sigma,split,value,vp
sys.path.insert(0,str(N.parent/'PairedAudit'))
from Many import check

J=2346320474383711003267
L=5753418748049134890191519193579519188845793892328189745893412745111069861751314484518717299703845551638145758191911171590851273


def main(data):
    assert __debug__
    ep=value(data)
    assert set(ep['ecpp'])=={str(J),str(L)}
    reg=registry(ep)
    assert all(reg(p) for p in (19,29,137,T,Q[2],A,187304926621,J,L))
    assert sigma(137,10)%J==0 and sigma(J,6)==29*L
    for s,tail in ((16,24),(18,22)):
        direct=((19,30),(T,2),(Q[2],6),(A,16),(187304926621,s),(137,10))
        assert split(direct,J)==([2,4,6,8,10],tail,1)
        j6=add(direct,J,6)
        x,out,d,live=arithmetic(j6)
        assert live and vp(d,L)==1 and split(j6,L)==([1],3,1)
        x2,_,d2,live2=arithmetic(add(j6,L,2))
        assert not live2 and x2*d2>B
        final=add(j6,L,1)
        xx,ss,dd,ok=arithmetic(final)
        assert ok and L%4==1 and sum(e%2 for _,e in final)==1
        targets=(Q[2],A,187304926621)
        assert all(p>(B//xx).bit_length()+1 and vp(ss,p)<dict(final)[p] for p in targets)
        # The independent historic backend tests all actual receiver returns,
        # with no h6-specific abundance bans beyond the fixed Euler slot.
        floor=check(16,187304926621,s,targets,override=final)
        print(json.dumps({'secondary':s,'bare_L_tail':3,'L_remaining':[1],
                          'L2_floor':len(str(x2*d2))-1,'independent_J6_price_floor':floor}),flush=True)


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
