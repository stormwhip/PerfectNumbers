"""Replay twelve exact child exclusions of the open (13,4):150 first fiber."""
import json
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
BASE=runpy.run_path(str(HERE.parent/'Replay.py'))
PIVOT=498301
ACCEPTED={40,58,60,64,66,70,72,78,82,84,88,90}
C,B,live,Verify=(BASE[k] for k in ('C','B','live','Verify'))


def main():
    if not __debug__:
        raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    domain,_=BASE['domain'](30941)
    _,oldopen=BASE['history'](domain)
    older=json.loads((HERE.parent/'Receipt.jsonl').read_bytes().splitlines()[-1])
    assert 150 in oldopen and 150 in older['open']
    state=C.State([(13,4),(30941,150)])
    assert not state.conflict and C.pc.prime64(PIVOT) and state.D%PIVOT==0
    a=1; allowed=[]
    while state.X*PIVOT**a<=B:
        if state.possible(PIVOT,a,1) and live(C.State([(13,4),(30941,150),(PIVOT,a)])):
            allowed.append(a)
        a+=1
    assert state.X*PIVOT**(a-1)<=B<state.X*PIVOT**a and a==303 and len(allowed)==27
    found={}
    for path in sorted(HERE.glob('A*.v22')):
        e=int(path.stem[1:]); assert path.stem==f'A{e}' and e in allowed and e not in found
        seed=BASE['seed'](30941,150)+f'exact {PIVOT} {e}\n'
        registry=BASE['load_registry'](HERE/'Registry.json') if e==40 else None
        result=Verify.verify_summary(seed,path.read_text(encoding='ascii'),registry=registry,collect_open=False)
        assert result.proved and result.open_leaves==0
        found[e]=result.closed_leaves
    assert set(found)==ACCEPTED
    receipt=dict(key=[13,4],first=150,pivot=PIVOT,domain=allowed,bare_tail=a,whole_first_closed=False,
                 remaining=sorted(set(allowed)-found.keys()),closures=sorted(found.items()),new_complete_keys=0)
    rendered=json.loads(json.dumps(receipt))
    if len(sys.argv)==2 and sys.argv[1]=='--record':
        with (HERE/'Receipt.json').open('x',encoding='ascii',newline='\n') as f:
            json.dump(rendered,f,indent=2);f.write('\n')
    else:
        assert len(sys.argv)==1 and rendered==json.loads((HERE/'Receipt.json').read_bytes())
    print(json.dumps(rendered,sort_keys=True))


if __name__=='__main__':main()
