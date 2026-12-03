"""Cold compose the complete alpha165 layer, if and only if all three arms pass."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import HERE,pinned,publish,CENSUS_SHA,SCOUT_SHA,Q5_SHA

PRIOR_SHA='49d4bbafa0ddebc492e65bdc33470b2cce58af500317d4eec09770e96b301b46'
REPO=HERE.parents[2]


def cold(path,*args):
    r=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],
                     cwd=REPO,check=True,capture_output=True,text=True,encoding='utf-8')
    return json.loads(r.stdout)


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--full',action='store_true',help='also cold-replay inherited cap history')
    args=p.parse_args()
    root=HERE.parent
    report=cold(HERE/'Replay.py',*(['--write'] if args.write else []))
    assert report['batch'] is None and not report['still_open'] and len(report['verified'])==158
    new={tuple(row['cell']) for row in report['verified']}
    assert len(new)==158 and {tuple(c) for c in report['requested']}==new
    arith=root/'Euler36165Scout'; scouts=root/'Euler36165StockScout'
    census=pinned(arith/'Census.json',CENSUS_SHA)
    s=pinned(scouts/'ScoutReceipt.json',SCOUT_SHA)
    g=pinned(arith/'Q5Receipt.json',Q5_SHA)
    assert not s['still_open_in_scout'] and all(x['closed'] is True for x in g)
    if args.full:
        assert cold(arith/'Census.py')==census
        assert cold(scouts/'Replay.py')==s
        assert cold(arith/'GuardedQ5.py')==g
    stock8={tuple(c['cell']) for c in s['verified']}; q5={tuple(c['cell']) for c in g}
    exact={(r['h'],r['alpha'],q) for r in census if r['alpha']==165 for q in r['open']}
    assert len(stock8)==8 and q5=={(102,165,5),(108,165,5)}
    assert not (new&stock8 or new&q5 or stock8&q5) and new|stock8|q5==exact
    prior=root/'Euler36169'; cap=pinned(prior/'CapIndependent165.json',PRIOR_SHA)
    if args.full: assert cold(prior/'ComposeCap.py','--full')==cap
    assert cap['key']==[3,6] and cap['prefix']==[[3,6],[1093,2],[398581,'h']]
    assert cap['bans']==[7,11,13,19,31] and cap['bound_digits']==2400
    assert cap['conditional_alpha_ceiling']=={'102':165,'108':165}
    for h in ('102','108'):
        old=cap['complete_layers_at_or_below_225'][h]
        assert 165 not in old and 161 not in old
        cap['complete_layers_at_or_below_225'][h]=[165]+old
        cap['conditional_alpha_ceiling'][h]=161
    cap['inherited_alpha165_receipt_sha256']=PRIOR_SHA
    cap['independent_alpha165_q5']=g
    path=HERE/'CapIndependent161.json'
    if args.write: publish(path,cap)
    if path.is_file(): assert json.loads(path.read_bytes())==cap
    print(json.dumps(cap,separators=(',',':')))


if __name__=='__main__':main()
