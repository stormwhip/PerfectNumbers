"""Cold compose exactly alpha169 under the published conditional alpha169 cap."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
PREVIOUS_SHA256='58bb08a08adaca8b457d38fce6233a31ef661d85480ff3db7bd545e8c0ad3dbe'


def cold(path,*args):
    r=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],
                     cwd=REPO,check=True,capture_output=True,text=True,encoding='utf-8')
    return json.loads(r.stdout.splitlines()[-1])


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--full',action='store_true',help='also cold replay the entire inherited cap chain')
    args=parser.parse_args()
    own=cold(HERE/'Replay.py',*(['--write'] if args.write else []))
    assert own['key']==[3,6] and own['terminal_prime']==398581 and len(own['new'])==9
    assert {(x['h'],x['alpha']):x['still_open'] for x in own['slices']}=={(102,169):[],(108,169):[]}
    before=HERE.parent/'Euler36173'
    raw=(before/'CapIndependent169.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==PREVIOUS_SHA256
    cap=json.loads(raw)
    if args.full: assert cold(before/'ComposeCap.py','--full')==cap
    assert cap['key']==[3,6] and cap['bound_digits']==2400
    assert cap['prefix']==[[3,6],[1093,2],[398581,'h']] and cap['bans']==[7,11,13,19,31]
    assert cap['conditional_alpha_ceiling']=={'102':169,'108':169}
    for h in ('102','108'):
        old=cap['complete_layers_at_or_below_225'][h]
        assert 169 not in old and 165 not in old
        cap['complete_layers_at_or_below_225'][h]=[169]+old
        cap['conditional_alpha_ceiling'][h]=165
    cap['inherited_alpha169_receipt_sha256']=PREVIOUS_SHA256
    doc=json.dumps(cap,separators=(',',':'))+'\n'
    target=HERE/'CapIndependent165.json'
    if args.write:
        with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
            f.write(doc); tmp=Path(f.name)
        tmp.replace(target)
    if target.is_file(): assert json.loads(target.read_bytes())==cap
    print(doc,end='')


if __name__=='__main__': main()
