"""Opt-in complete alpha177 cap; never promotes incomplete sub-slices."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]


def cold(path,*args):
    r=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],
                     cwd=REPO,check=True,capture_output=True,text=True,encoding='utf-8')
    return json.loads(r.stdout.splitlines()[-1])


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    own=cold(HERE/'Replay.py','--except-q5',*(['--write'] if args.write else []))
    assert own['key']==[3,6] and own['terminal_prime']==398581 and len(own['new'])==101
    assert {(x['h'],x['alpha']):x['still_open'] for x in own['slices']}=={(102,177):[5],(108,177):[]}
    guard=cold(HERE/'GuardedQ5.py')
    assert guard==json.loads((HERE/'Q5Receipt.json').read_bytes())
    assert guard['cell']==[102,177,5] and guard['closed'] is True
    before=HERE.parent/'Euler36181'
    cap=cold(before/'ComposeCap.py','--independent-q5')
    assert cap==json.loads((before/'CapIndependent177.json').read_bytes())
    assert cap['key']==[3,6] and cap['bound_digits']==2400
    assert cap['prefix']==[[3,6],[1093,2],[398581,'h']] and cap['bans']==[7,11,13,19,31]
    assert cap['conditional_alpha_ceiling']=={'102':177,'108':177}
    for h in ('102','108'):
        old=cap['complete_layers_at_or_below_225'][h]
        assert 177 not in old and 173 not in old
        cap['complete_layers_at_or_below_225'][h]=[177]+old
        cap['conditional_alpha_ceiling'][h]=173
    cap['independent_h102_alpha177_q5']=guard
    doc=json.dumps(cap,separators=(',',':'))+'\n'
    target=HERE/'CapIndependent173.json'
    if args.write:
        with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
            f.write(doc); tmp=Path(f.name)
        tmp.replace(target)
    if target.is_file(): assert json.loads(target.read_bytes())==cap
    print(doc,end='')


if __name__=='__main__': main()
