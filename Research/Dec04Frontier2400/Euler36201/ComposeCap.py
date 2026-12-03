"""Opt-in cold composition, lowering the ceiling only at the completed height."""
import argparse
import json
import tempfile
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]


def cold(path,*args):
    r=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],
                     cwd=REPO,check=True,capture_output=True,text=True,encoding='utf-8')
    return json.loads(r.stdout.splitlines()[-1])


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='atomically publish the checked composition receipt')
    parser.add_argument('--independent-q457',action='store_true',help='also replay the separate exact q457 splitter')
    args=parser.parse_args()
    prior=cold(HERE.parent/'Euler36205'/'ComposeCap.py','--endpoint')
    assert prior['key']==[3,6] and prior['prefix']==[[3,6],[1093,2],[398581,'h']]
    assert prior['bans']==[7,11,13,19,31] and prior['bound_digits']==2400
    assert prior['conditional_alpha_ceiling']=={'102':201,'108':201}
    new=cold(HERE/'Replay.py')
    assert new['key']==[3,6] and new['terminal_prime']==398581
    assert {(r['h'],r['alpha']) for r in new['slices']}=={(102,201),(108,201)}
    assert len(new['new'])==40
    residual={str(r['h']):r['still_open'] for r in new['slices']}
    assert residual=={'102':[457],'108':[]}
    if args.independent_q457:
        run=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                            str(HERE/'GuardedJoint457.py'),'--split'],cwd=REPO,check=True,
                           capture_output=True,text=True,encoding='utf-8')
        detail=json.loads(run.stdout)
        assert detail==json.loads((HERE/'Split457Complete.json').read_bytes())
        assert detail['scope']==[102,201,457] and not detail['open_after_independent_child_check']
        residual['102']=[]
        prior['independent_q457']='exhaustive checked 46663 splitter, not a stock V22 certificate'
    for h in ('102','108'):
        covered=set(prior['complete_layers_at_or_below_225'][h])
        if not residual[h]: covered.add(201)
        assert 197 in covered
        a=prior['conditional_alpha_ceiling'][h]
        while a in covered:a-=4
        assert a==(193 if args.independent_q457 or h=='108' else 201)
        prior['complete_layers_at_or_below_225'][h]=sorted(covered)
        prior['conditional_alpha_ceiling'][h]=a
    text=json.dumps(prior,separators=(',',':'))+'\n'
    out=HERE/('CapIndependent193.json' if args.independent_q457 else 'Cap.json')
    if args.write:
        with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
            f.write(text); tmp=Path(f.name)
        tmp.replace(out)
    assert json.loads(out.read_bytes())==prior
    print(text,end='',flush=True)


if __name__=='__main__':main()
