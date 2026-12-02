"""Two exact stock subcases of the still-open f2.h4 cell."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
C=runpy.run_path(str(H.parent/'Replay.py'))
B=C['C']; V=C['Verify']; P=147136328051


def main():
    assert __debug__
    reg=C['load_registry'](H.parent/'Registry.json')
    _,_,_,rem=C['cases'](reg)
    assert (2,4) in rem and not (H.parent/'Certificates'/'F2_4.v22').exists()
    q=C['SECOND'][2]
    sigma=B.sigma(q,4)
    assert all(reg(r) and B.valuation(sigma,r)==1 for r in (121350421711,P))
    dom,tail=C['kids']([(19,30),(C['T'],2),(q,4)],P)
    assert dom==list(range(2,75,2)) and tail==152
    stat={}
    for e in (72,74):
        assert e in dom
        r=V.verify_summary(C['seed'](2,4)+f'exact {P} {e}\n',(H/f'H{e}.v22').read_text(encoding='ascii'),
                           registry=reg,collect_open=False)
        assert r.proved and r.open_leaves==0
        stat[e]=r.closed_leaves
    assert stat=={72:34,74:1}
    print(json.dumps(dict(status='OPEN',key=[19,30],f=2,h=4,pivot=P,native_closed_leaves=stat,
                          closed=sorted(stat),remaining=sorted(set(dom)-stat.keys()),bare_tail=tail),sort_keys=True))


if __name__=='__main__':main()
