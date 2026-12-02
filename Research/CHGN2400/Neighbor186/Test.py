"""Reject omitted windows and invalid witness data; check order impact."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import S,HERE,Neighbors,need,replay,gap_bytes


def rejects(fn,fragment):
    try:fn()
    except ValueError as e:need(fragment in str(e),str(e))
    else:raise ValueError('invalid proof passed: '+fragment)


def main():
    sys.set_int_max_str_digits(0)
    heights=[int(s) for s in sys.argv[1:]] or [186,184]
    for h in heights:
        tool=Neighbors(cert=HERE/f'H{h}.json.gz',reuse_186=h==184)
        key,rows=next(iter(tool.new.items())); check=S.S.B.P.check_new
        need(not list(check(key,rows)),'unexpected divisor')
        bad=deepcopy(rows);bad[-1][0]+=1
        rejects(lambda:list(check(key,bad)),'subwindow endpoint outside gap')
        bad=deepcopy(rows);bad[0][1][2][0][0]+=1
        rejects(lambda:list(check(key,bad)),'not in the integer row lattice')
        del tool.new[key]
        rejects(lambda:replay(h,tool),'uncovered h208 interval')
        print('PASS gap omission, endpoint, row mutation:',h,flush=True)
    before=Neighbors(collect=True);after=Neighbors(collect=True)
    a=replay(186,before,pinned=False,admit_new_order=False);b=replay(186,after)
    need(a==b and gap_bytes(before.gaps)==gap_bytes(after.gaps),'unexpected order-admission impact')
    print('PASS order admission leaves exact gap coordinates unchanged')


if __name__=='__main__':main()
