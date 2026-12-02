"""Two exact stock child exclusions inside the still-open f2.h1 cell."""
import json,runpy
from pathlib import Path
H=Path(__file__).resolve().parent
P=runpy.run_path(str(H.parent/'Replay.py'))
A=79231663810543
Z=1368002308501049720943852205382042557991811143693371561411789


def main():
    assert __debug__
    reg=P['load_registry'](H.parent/'Registry.json')
    *_,rem=P['cases'](reg)
    assert (2,1) in rem and not (H.parent/'Certificates'/'F2_1.v22').exists()
    q=P['SECOND'][2]; assert q%4==1 and q+1==2*7*A*Z and all(reg(r) for r in (7,A,Z))
    domain,tail=P['kids']([(19,30),(P['T'],2),(q,1)],Z)
    assert domain==list(range(2,19,2)) and tail==37
    for h in (14,18):
        r=P['Verify'].verify_summary(P['seed'](2,1)+f'exact {Z} {h}\n',(H/f'H{h}.v22').read_text(encoding='ascii'),
                                     registry=reg,collect_open=False)
        assert r.proved and r.closed_leaves==1 and r.open_leaves==0
    print(json.dumps(dict(status='OPEN',key=[19,30],f=2,h=1,forced=Z,bare_tail=tail,
                          closed=[14,18],remaining=sorted(set(domain)-{14,18})),sort_keys=True))


if __name__=='__main__':main()
