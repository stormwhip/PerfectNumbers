"""Negative controls on complete h208 replay and fresh witness arithmetic."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import HERE,H208,check_new,need,replay


def rejects(fn,message):
    try:
        fn()
    except ValueError as exc:
        need(message in str(exc),str(exc))
    else:
        raise ValueError('invalid proof passed: '+message)


def main():
    sys.set_int_max_str_digits(0)
    h=H208(HERE/'Certificate.json.gz')
    key,entry=next(iter(h.new.items()))
    need(not list(check_new(key,entry)),'unexpected divisor')
    rejects(lambda:list(check_new(key,[])),'bad number of gap subwindows')
    outside=deepcopy(entry);outside[-1][0]+=1
    rejects(lambda:list(check_new(key,outside)),'subwindow endpoint outside gap')
    outside=deepcopy(entry);outside[-1][0]-=1
    # Direct verification is not allowed to masquerade as a long-window proof.
    outside[0][1]='direct'
    rejects(lambda:list(check_new(key,outside)),'direct window too large')
    bad=deepcopy(entry);bad[0][1][2][0][0]+=1
    rejects(lambda:list(check_new(key,bad)),'not in the integer row lattice')
    zero=deepcopy(entry);zero[0][1][2][0]=[0]*zero[0][1][0]
    rejects(lambda:list(check_new(key,zero)),'strict norm inequality')
    del h.new[key]
    rejects(lambda:replay(h),'uncovered h208 interval')
    print('PASS h208 omission, window tampering, and strict membership/shortness controls')


if __name__=='__main__':main()
