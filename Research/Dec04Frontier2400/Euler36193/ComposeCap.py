"""Opt-in cold composition to conditional Euler ceiling 181 at both exact heights."""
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
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='atomically save the complete checked cap receipt')
    a=p.parse_args()
    prior=cold(HERE.parent/'Euler36201'/'ComposeCap.py','--independent-q457')
    assert prior['key']==[3,6] and prior['prefix']==[[3,6],[1093,2],[398581,'h']]
    assert prior['bound_digits']==2400 and prior['bans']==[7,11,13,19,31]
    assert prior['conditional_alpha_ceiling']=={'102':193,'108':193}
    own=cold(HERE/'Replay.py')
    assert own['key']==[3,6] and own['terminal_prime']==398581 and len(own['new'])==55
    assert {(x['h'],x['alpha']) for x in own['slices']}=={(102,193),(108,193)}
    assert all(not x['still_open'] for x in own['slices'])
    for h in ('102','108'):
        empty=set(prior['complete_layers_at_or_below_225'][h])|{193}
        ceiling=193
        while ceiling in empty: ceiling-=4
        assert ceiling==181  # 189 and 185 are already entirely closed at both heights.
        prior['complete_layers_at_or_below_225'][h]=sorted(empty)
        prior['conditional_alpha_ceiling'][h]=ceiling
    text=json.dumps(prior,separators=(',',':'))+'\n'
    target=HERE/'Cap181.json'
    if a.write:
        with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
            f.write(text); tmp=Path(f.name)
        tmp.replace(target)
    assert json.loads(target.read_bytes())==prior
    print(text,end='')


if __name__=='__main__':main()
