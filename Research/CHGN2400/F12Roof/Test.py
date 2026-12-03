"""Fail closed under omitted parity, wrong multiplicity, or missing intervals."""
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import Replay as R


def fails(run, text):
    try:run()
    except ValueError as e:
        if text not in str(e):raise
    else:raise ValueError('mutation unexpectedly passed: '+text)


def main():
    sys.set_int_max_str_digits(0)
    original=R.GROUPS
    with patch.object(R,'GROUPS',original[:1]):
        fails(lambda:R.replay(210),'expected certified extra factors exactly once')
    with patch.object(R,'GROUPS',((*original[0],264811),original[1])):
        fails(lambda:R.replay(210),'expected certified extra factors exactly once')
    actual=R.divisor_tool
    def no_overlap(h):
        t=actual(h);t.index.clear();return t
    with patch.object(R,'divisor_tool',no_overlap):
        fails(lambda:R.replay(210),'uncovered h208 interval')
    print('PASS omitted parity group, invalid multiplicity, and missing inherited coverage')


if __name__=='__main__':main()
