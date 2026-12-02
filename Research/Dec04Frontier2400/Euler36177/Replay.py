"""Exact V22 graft at selected residual Euler exponents, with immutable prior census."""
import argparse
from functools import cache
import json
from pathlib import Path
import re
import sys
import tempfile

HERE=Path(__file__).resolve().parent
V=HERE.parents[1]/'ProofTreeV22'
sys.path.insert(0,str(V))
from Euler36Lower import BAN,P
sys.path.insert(0,str(HERE))
from Verify import verify_summary
from BigPrime import load_registry
from Census import records
TARGET={177:None}


def label(h,a,q): return f'H{h}A{a}Q{q}'


def seed(h,a,q):
    return 'V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in ((3,6),(1093,2),(P,h),(q,a)))+''.join(f'ban {p}\n' for p in BAN)


@cache
def history():
    census=records()
    assert census==json.loads((HERE/'Census.json').read_bytes())
    hist={(r['h'],r['alpha']):r['open'] for r in census if r['alpha'] in TARGET}
    assert [len(hist[h,177]) for h in (102,108)]==[57,45]
    return hist


def target(hist):
    return {(h,a,q) for (h,a),vals in hist.items() for q in vals if TARGET[a] is None or q in TARGET[a]}


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--prepare',action='store_true')
    g.add_argument('--except-q5',action='store_true',help='require all 101 stock cells, omitting independent h102 q=5')
    g.add_argument('--scout',action='store_true',help='verify the five original scout certificates only')
    p.add_argument('--write',action='store_true',help='atomically write the selected verified receipt')
    args=p.parse_args()
    if args.prepare and args.write:
        p.error('--write is only valid when replaying certificates')
    hist=history(); wanted=target(hist)
    if args.prepare:
        w=HERE/'Work';w.mkdir(exist_ok=True)
        for h,a,q in sorted(wanted): (w/(label(h,a,q)+'.seed')).write_text(seed(h,a,q),encoding='ascii')
        print(json.dumps({f'{h},{a}':qs for (h,a),qs in hist.items()}));return
    regfile=HERE/'Registry.json'; reg=load_registry(regfile) if regfile.is_file() else None
    scout={(102,177,29),(102,177,2557),(102,177,2593),(108,177,73),(108,177,2017)}
    new=set(); lines=[]
    for path in sorted((HERE/'Certificates').glob('*.v22')):
        coord=tuple(map(int,re.fullmatch(r'H(\d+)A(\d+)Q(\d+)',path.stem).groups()))
        assert coord in wanted and coord not in new
        if args.except_q5 and coord==(102,177,5): continue
        if args.scout and coord not in scout: continue
        result=verify_summary(seed(*coord),path.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert result.proved and not result.open_leaves and result.closed_leaves==1
        new.add(coord)
        lines.append(json.dumps({'cell':coord,'closed_leaves':result.closed_leaves,'operators':result.operators}))
    assert new<=wanted and len(wanted)==102
    if args.scout:
        assert new==scout
    else:
        expected={(102,177,5)} if args.except_q5 else set()
        assert wanted-new==expected and (108,177,5) not in wanted
    lines.append(json.dumps({'key':[3,6],'terminal_prime':P,'new':sorted(new),'slices':[
        {'h':h,'alpha':a,'prior_residual':qs,'still_open':[q for q in qs if (h,a,q) not in new]}
        for (h,a),qs in sorted(hist.items())]}))
    text='\n'.join(lines)+'\n'
    receipt=HERE/('ReceiptExceptQ5.jsonl' if args.except_q5 else 'ScoutReceipt.jsonl' if args.scout else 'Receipt.jsonl')
    if args.write:
        with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
            f.write(text); tmp=Path(f.name)
        tmp.replace(receipt)
    if receipt.is_file(): assert receipt.read_text(encoding='ascii')==text
    print(text,end='',flush=True)


if __name__=='__main__':main()
