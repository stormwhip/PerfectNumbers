"""Negative controls for exact gap coverage and old/new receipt segregation."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import HERE,Neighbors,P,need,replay


def rejects(fn,fragment):
    try:fn()
    except ValueError as exc:need(fragment in str(exc),str(exc))
    else:raise ValueError('invalid proof passed: '+fragment)


def main():
    sys.set_int_max_str_digits(0)
    heights=[int(q) for q in sys.argv[1:]] or [204,198]
    for height in heights:
        t=Neighbors(HERE/f'H{height}.json.gz')
        key,first=next(iter(t.new.items()))
        need(not list(P.check_new(key,first)),'unexpected divisor')
        bad=deepcopy(first);bad[-1][0]+=1
        rejects(lambda:list(P.check_new(key,bad)),'subwindow endpoint outside gap')
        bad=deepcopy(first);bad[0][1][2][0][0]+=1
        rejects(lambda:list(P.check_new(key,bad)),'not in the integer row lattice')
        del t.new[key]
        rejects(lambda:replay(height,t),'uncovered h208 interval')
        print('PASS gap omission and tampering for',height,flush=True)


if __name__=='__main__':main()
