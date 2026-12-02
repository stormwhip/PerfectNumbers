"""Cold compose exact 181; stock and independent-q5 cap receipts are distinct."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]


def cold(path,*args):
    result=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],
                          cwd=REPO,check=True,capture_output=True,text=True,encoding='utf-8')
    return json.loads(result.stdout.splitlines()[-1])


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--independent-q5',action='store_true')
    g.add_argument('--both',action='store_true',help='cold-replay shared stock inputs once, then verify both cap arms')
    args=p.parse_args()
    previous=HERE.parent/'Euler36193'
    prior=cold(previous/'ComposeCap.py')
    assert prior==json.loads((previous/'Cap181.json').read_bytes())
    assert prior['key']==[3,6] and prior['prefix']==[[3,6],[1093,2],[398581,'h']]
    assert prior['bound_digits']==2400 and prior['bans']==[7,11,13,19,31]
    assert prior['conditional_alpha_ceiling']=={'102':181,'108':181}
    own=cold(HERE/'Replay.py','--except-q5',*(['--write'] if args.write else []))
    assert own['key']==[3,6] and own['terminal_prime']==398581 and len(own['new'])==66
    assert {(x['h'],x['alpha']):x['still_open'] for x in own['slices']}=={(102,181):[5],(108,181):[]}
    for independent in ([False,True] if args.both else [args.independent_q5]):
        cap=deepcopy(prior)
        if independent:
            q5=cold(HERE/'GuardedQ5.py')
            assert q5['cell']==[102,181,5] and q5['closed'] is True
            cap['independent_h102_alpha181_q5']=q5
        for h in (('102','108') if independent else ('108',)):
            old=cap['complete_layers_at_or_below_225'][h]
            assert 181 not in old and 177 not in old
            cap['complete_layers_at_or_below_225'][h]=sorted([181]+old)
            cap['conditional_alpha_ceiling'][h]=177
        doc=json.dumps(cap,separators=(',',':'))+'\n'
        target=HERE/('CapIndependent177.json' if independent else 'Cap.json')
        if args.write:
            with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
                f.write(doc); tmp=Path(f.name)
            tmp.replace(target)
        if target.is_file(): assert json.loads(target.read_bytes())==cap
        print(doc,end='')


if __name__=='__main__': main()
