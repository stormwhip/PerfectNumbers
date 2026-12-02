"""Reject gap omission, endpoints, and coefficients for either independent cell."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import B,HERE,HEIGHTS,Neighbors,need,replay


def rejects(fn,fragment):
    try:fn()
    except ValueError as e:need(fragment in str(e),str(e))
    else:raise ValueError('invalid proof passed: '+fragment)


def main():
    sys.set_int_max_str_digits(0)
    for h in [int(s) for s in sys.argv[1:]] or HEIGHTS:
        tool=Neighbors(cert=HERE/f'H{h}.json.gz')
        key,rows=next(iter(tool.new.items()))
        need(not list(B.P.check_new(key,rows)),'unexpected divisor')
        bad=deepcopy(rows);bad[-1][0]+=1
        rejects(lambda:list(B.P.check_new(key,bad)),'subwindow endpoint outside gap')
        bad=deepcopy(rows);bad[0][1][2][0][0]+=1
        rejects(lambda:list(B.P.check_new(key,bad)),'not in the integer row lattice')
        del tool.new[key]
        rejects(lambda:replay(h,tool),'uncovered h208 interval')
        print('PASS gap omission, endpoint, and row mutation:',h,flush=True)


if __name__=='__main__':main()
