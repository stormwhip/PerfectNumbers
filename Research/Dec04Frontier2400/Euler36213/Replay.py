"""Exact V22 graft at selected residual Euler exponents, with immutable prior census."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
V=HERE.parents[1]/'ProofTreeV22'
sys.path.insert(0,str(V))
from Euler36Lower import BAN,P,PACKETS
from Verify import verify_summary
from BigPrime import load_registry
TARGET={213:None}


def label(h,a,q): return f'H{h}A{a}Q{q}'


def seed(h,a,q):
    return 'V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in ((3,6),(1093,2),(P,h),(q,a)))+''.join(f'ban {p}\n' for p in BAN)


def history():
    hist={}
    for name,digest,*_ in PACKETS:
        raw=(V/'Certificates'/name).read_bytes().replace(b'\r\n',b'\n')
        assert sha256(raw).hexdigest()==digest
        d=json.loads(raw)
        assert d['scope']=={'key':[3,6],'ordinary_prefix':[[3,6],[1093,2]],'terminal_prime':P,'ban':list(BAN),'bound_digits':2400}
        for r in d['slices']:
            h,a=r['h'],r['alpha']
            if a not in TARGET:continue
            vals=r['open_bases']; assert vals==[i['q'] for i in r['pairs'] if i['kind']=='open']
            assert (h,a) not in hist
            hist[h,a]=vals
    assert hist=={(102,213):[73,157,193,229,277,313,397,409,421,457,541,577,613,661,673,709],
                  (108,213):[73,157,193,229,277,313,397,409,421,457,541]}
    return hist


def target(hist):
    return {(h,a,q) for (h,a),vals in hist.items() for q in vals if TARGET[a] is None or q in TARGET[a]}


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--prepare',action='store_true')
    g.add_argument('--allow-partial',action='store_true',help='diagnostics only; do not require the entire graft')
    args=p.parse_args()
    hist=history(); wanted=target(hist)
    if args.prepare:
        w=HERE/'Work';w.mkdir(exist_ok=True)
        for h,a,q in sorted(wanted): (w/(label(h,a,q)+'.seed')).write_text(seed(h,a,q),encoding='ascii')
        print(json.dumps({f'{h},{a}':qs for (h,a),qs in hist.items()}));return
    regfile=HERE/'Registry.json'; reg=load_registry(regfile) if regfile.is_file() else None
    new=set()
    for path in sorted((HERE/'Certificates').glob('*.v22')):
        coord=tuple(map(int,re.fullmatch(r'H(\d+)A(\d+)Q(\d+)',path.stem).groups()))
        assert coord in wanted and coord not in new
        result=verify_summary(seed(*coord),path.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert result.proved and not result.open_leaves
        new.add(coord)
        print(json.dumps({'cell':coord,'closed_leaves':result.closed_leaves,'operators':result.operators}),flush=True)
    if not args.allow_partial:
        assert new==wanted and len(new)==27
    print(json.dumps({'key':[3,6],'terminal_prime':P,'new':sorted(new),'slices':[
        {'h':h,'alpha':a,'prior_residual':qs,'still_open':[q for q in qs if (h,a,q) not in new]}
        for (h,a),qs in sorted(hist.items())]}),flush=True)


if __name__=='__main__':main()
