"""Negative controls for h190 witness coverage and polynomial validity."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import S,HERE,Neighbors,need,replay


def rejects(fn,fragment):
    try:fn()
    except ValueError as e:need(fragment in str(e),str(e))
    else:raise ValueError('invalid proof passed: '+fragment)


def main():
    sys.set_int_max_str_digits(0)
    tool=Neighbors(cert=HERE/'H190.json.gz')
    key,rows=next(iter(tool.new.items()))
    check=S.B.P.check_new
    need(not list(check(key,rows)),'unexpected divisor')
    bad=deepcopy(rows);bad[-1][0]+=1
    rejects(lambda:list(check(key,bad)),'subwindow endpoint outside gap')
    bad=deepcopy(rows);bad[0][1][2][0][0]+=1
    rejects(lambda:list(check(key,bad)),'not in the integer row lattice')
    del tool.new[key]
    rejects(lambda:replay(190,tool),'uncovered h208 interval')
    print('PASS h190 gap omission, endpoint and lattice row mutations')


if __name__=='__main__':main()
